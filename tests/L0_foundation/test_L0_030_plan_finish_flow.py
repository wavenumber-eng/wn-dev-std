from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from config_fixtures import standard_config

PLAN = "pcb-a0"
TEMPLATE_STEPS = ("work", "design-doc-intent-audit", "test-runtime-impact-audit", "external-review")


def test_plan_finishes_and_closes_through_commands_only(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    assert cli(tmp_path, "plan", "create", PLAN, "--title", "PCB A0").returncode == 0

    for step_id in TEMPLATE_STEPS[:-1]:
        assert cli(tmp_path, "plan", "step", "status", PLAN, step_id, "done").returncode == 0
    last = cli(tmp_path, "plan", "step", "status", PLAN, "external-review", "done")
    signoff = cli(tmp_path, "plan", "criterion", "status", PLAN, "signoff", "met")
    preview = cli(tmp_path, "plan", "close", PLAN)
    closed = cli(tmp_path, "plan", "close", PLAN, "--delete")
    audit = cli(tmp_path, "audit", "--scope", "docs.plans")

    assert last.returncode == 0
    assert "set exit criterion external-review to met" in last.stdout
    assert "status is now pending" in last.stdout
    assert f"next: dev-std plan close {PLAN}" in last.stdout
    assert signoff.returncode == 0
    assert preview.returncode == 0
    assert "All 4 exit criteria are met" in preview.stdout
    assert closed.returncode == 0
    assert not (tmp_path / "docs" / "plans" / PLAN).exists()
    assert (tmp_path / "docs" / "plans").is_dir()
    assert audit.returncode == 0


def test_plan_files_are_written_with_lf_line_endings(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    cli(tmp_path, "plan", "create", PLAN, "--title", "PCB A0")
    cli(tmp_path, "plan", "step", "status", PLAN, "work", "active")
    cli(tmp_path, "log", "create", PLAN, "work", "--body", "Started.")

    plan_dir = tmp_path / "docs" / "plans" / PLAN
    written = [plan_dir / "plan.md", *sorted((plan_dir / "logs").glob("*.md"))]

    assert len(written) == 2
    assert all(b"\r\n" not in path.read_bytes() for path in written)


def test_criterion_list_and_unknown_criterion(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    cli(tmp_path, "plan", "create", PLAN, "--title", "PCB A0")

    listed = cli(tmp_path, "plan", "criterion", "list", PLAN)
    unknown = cli(tmp_path, "plan", "criterion", "status", PLAN, "ship-it", "met")

    assert listed.returncode == 0
    assert "- signoff [pending] Focused signoff passes" in listed.stdout
    assert unknown.returncode == 1
    assert "exit criterion not found: ship-it" in unknown.stdout
    assert "signoff" in unknown.stdout


def test_reopened_step_reopens_its_criterion(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    cli(tmp_path, "plan", "create", PLAN, "--title", "PCB A0")
    cli(tmp_path, "plan", "step", "status", PLAN, "work", "done")
    cli(tmp_path, "plan", "step", "status", PLAN, "design-doc-intent-audit", "done")

    reopened = cli(tmp_path, "plan", "step", "status", PLAN, "design-doc-intent-audit", "active")
    listed = cli(tmp_path, "plan", "criterion", "list", PLAN)

    assert reopened.returncode == 0
    assert "set exit criterion design-doc-intent-audit to pending" in reopened.stdout
    assert "- design-doc-intent-audit [pending]" in listed.stdout


def test_meeting_every_criterion_waits_for_the_active_step(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    cli(tmp_path, "plan", "create", PLAN, "--title", "PCB A0")
    cli(tmp_path, "plan", "step", "add", PLAN, "docs", "--title", "Write docs")
    for step_id in TEMPLATE_STEPS:
        cli(tmp_path, "plan", "step", "status", PLAN, step_id, "done")
    cli(tmp_path, "plan", "step", "status", PLAN, "docs", "active")

    refused = cli(tmp_path, "plan", "criterion", "status", PLAN, "signoff", "met")

    assert refused.returncode == 1
    assert "finish that step first" in refused.stdout
    assert cli(tmp_path, "audit", "--scope", "docs.plans").returncode == 0


def test_close_keeps_a_plan_root_that_holds_the_plan_directly(tmp_path: Path) -> None:
    write_plan_config(tmp_path, roots='["docs/plans", "apps/tool/plan"]')
    cli(tmp_path, "plan", "create", "tool", "--title", "Tool", "--plan-root", "apps/tool/plan")
    nested = tmp_path / "apps" / "tool" / "plan" / "tool"
    (nested / "plan.md").rename(tmp_path / "apps" / "tool" / "plan" / "plan.md")
    nested.rmdir()
    for step_id in TEMPLATE_STEPS:
        cli(tmp_path, "plan", "step", "status", "tool", step_id, "done")
    cli(tmp_path, "plan", "criterion", "status", "tool", "signoff", "met")

    closed = cli(tmp_path, "plan", "close", "tool", "--delete")

    assert closed.returncode == 0
    assert not (tmp_path / "apps" / "tool" / "plan" / "plan.md").exists()
    assert (tmp_path / "apps" / "tool" / "plan").is_dir()


def cli(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wn_dev_std", *args],
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
    )


def write_plan_config(root: Path, roots: str = '["docs/plans"]') -> None:
    path = root / "dev-std.toml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        standard_config(
            extra=f"""
            [documentation.plans]
            roots = {roots}
            """,
        ),
        encoding="utf-8",
    )
