"""Plan closeout assessment and explicit temporary-file removal."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from wn_dev_std.plan_hygiene import (
    CLOSEOUT_STATUS_TEXT,
    PLAN_CLOSEOUT_STATUS_ALIASES,
    STILL_ACTIVE_TEXT,
    PlanCatalog,
    PlanRecord,
)
from wn_dev_std.plan_reader import PlanReadContext

_FINISHED_PLAN_TEXTS = (CLOSEOUT_STATUS_TEXT, STILL_ACTIVE_TEXT)
_CLOSABLE_STATUSES = ("active", "pending", *PLAN_CLOSEOUT_STATUS_ALIASES)


class PlanCloseoutError(RuntimeError):
    """Raised when plan closeout cannot be safely assessed or applied."""


@dataclass(frozen=True, slots=True)
class PlanCloseoutAssessment:
    """Closeout readiness and the exact temporary files in scope."""

    plan_id: str
    root: Path
    plan_path: Path
    log_paths: tuple[Path, ...]
    step_count: int
    exit_criterion_count: int
    blockers: tuple[str, ...]
    kept_dirs: tuple[Path, ...] = ()

    @property
    def ready(self) -> bool:
        """Return whether the plan metadata is ready for closeout."""
        return not self.blockers


def assess_plan_closeout(context: PlanReadContext, plan_id: str) -> PlanCloseoutAssessment:
    """Assess whether a plan can be removed; other plans' problems never block it."""
    catalog = context.catalog
    plan = _required_plan(catalog, plan_id)
    blockers = _plan_state_blockers(plan)
    blockers.extend(_plan_file_blockers(catalog.failures, plan.relative_path))
    blockers.extend(_dependent_plan_blockers(catalog, plan_id))
    return PlanCloseoutAssessment(
        plan_id=plan_id,
        root=catalog.root,
        plan_path=_checked_catalog_path(catalog.root, plan.relative_path),
        log_paths=_plan_log_paths(catalog, plan_id),
        step_count=len(plan.steps),
        exit_criterion_count=len(plan.exit_criteria),
        blockers=tuple(blockers),
        kept_dirs=tuple(catalog.root / plan_root for plan_root in catalog.plan_roots),
    )


def delete_closed_plan(assessment: PlanCloseoutAssessment) -> tuple[Path, ...]:
    """Delete the exact plan and attached log files, then the folders they leave empty."""
    if not assessment.ready:
        raise PlanCloseoutError("plan is not ready for closeout")
    paths = (*assessment.log_paths, assessment.plan_path)
    _preflight_closeout_paths(assessment.root, paths)
    for path in paths:
        try:
            path.unlink()
        except OSError as exc:
            raise PlanCloseoutError(f"could not delete closeout file: {path}: {exc}") from exc
    return (*paths, *_remove_empty_plan_dirs(assessment, paths))


def _remove_empty_plan_dirs(
    assessment: PlanCloseoutAssessment,
    deleted: tuple[Path, ...],
) -> tuple[Path, ...]:
    """Remove the plan's own folders once empty; never a plan root or the project root."""
    kept = {path.resolve() for path in (assessment.root, *assessment.kept_dirs)}
    candidates = {path.parent for path in deleted}
    removed: list[Path] = []
    for folder in sorted(candidates, key=lambda item: len(item.parts), reverse=True):
        if folder.resolve() in kept or not folder.is_dir() or any(folder.iterdir()):
            continue
        try:
            folder.rmdir()
        except OSError:
            continue
        removed.append(folder)
    return tuple(removed)


def _required_plan(catalog: PlanCatalog, plan_id: str) -> PlanRecord:
    matches = [item for item in catalog.plans if item.plan_id == plan_id]
    if not matches:
        raise PlanCloseoutError(f"plan not found: {plan_id}")
    if len(matches) > 1:
        paths = ", ".join(item.relative_path for item in matches)
        raise PlanCloseoutError(f"plan id {plan_id} is used by more than one plan: {paths}")
    return matches[0]


def _plan_file_blockers(failures: tuple[str, ...], plan_path: str) -> list[str]:
    """Problems in the plan's own file, except the ones that only say it is finished."""
    prefix = f"{plan_path}: "
    return [
        "fix the plan file first: " + failure.removeprefix(prefix)
        for failure in failures
        if failure.startswith(prefix) and not any(text in failure for text in _FINISHED_PLAN_TEXTS)
    ]


def _plan_state_blockers(plan: PlanRecord) -> list[str]:
    blockers: list[str] = []
    if plan.status not in _CLOSABLE_STATUSES:
        blockers.append(
            f"plan status is {plan.status!r} (run: dev-std plan status {plan.plan_id} pending)"
        )
    unfinished_steps = [step.step_id for step in plan.steps if step.status != "done"]
    if unfinished_steps:
        blockers.append(
            "steps not done: "
            + ", ".join(unfinished_steps)
            + f" (run: dev-std plan step status {plan.plan_id} <step> done)"
        )
    unmet_criteria = [
        criterion.criterion_id for criterion in plan.exit_criteria if criterion.status != "met"
    ]
    if unmet_criteria:
        blockers.append(
            "exit criteria not met: "
            + ", ".join(unmet_criteria)
            + f" (run: dev-std plan criterion status {plan.plan_id} <criterion> met)"
        )
    return blockers


def _dependent_plan_blockers(catalog: PlanCatalog, plan_id: str) -> list[str]:
    dependents = sorted(plan.plan_id for plan in catalog.plans if plan_id in plan.depends_on)
    if not dependents:
        return []
    return ["dependent plans still reference this plan: " + ", ".join(dependents)]


def _plan_log_paths(catalog: PlanCatalog, plan_id: str) -> tuple[Path, ...]:
    return tuple(
        _checked_catalog_path(catalog.root, log.relative_path)
        for log in catalog.logs
        if log.plan_id == plan_id
    )


def _checked_catalog_path(root: Path, relative_path: str) -> Path:
    resolved_root = root.resolve()
    path = resolved_root / relative_path
    try:
        path.resolve().relative_to(resolved_root)
    except (OSError, ValueError) as exc:
        raise PlanCloseoutError(f"closeout path escapes project root: {relative_path}") from exc
    return path


def _preflight_closeout_paths(root: Path, paths: tuple[Path, ...]) -> None:
    resolved_root = root.resolve()
    for path in paths:
        try:
            path.resolve().relative_to(resolved_root)
        except (OSError, ValueError) as exc:
            raise PlanCloseoutError(f"closeout path escapes project root: {path}") from exc
        if not path.exists():
            raise PlanCloseoutError(f"closeout file does not exist: {path}")
        if not path.is_file():
            raise PlanCloseoutError(f"closeout path is not a file: {path}")
