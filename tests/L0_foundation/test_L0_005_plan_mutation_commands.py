from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from config_fixtures import standard_config


def test_plan_create_writes_compliant_plan(tmp_path: Path) -> None:
    write_plan_config(tmp_path)

    result = run_cli(
        tmp_path,
        "plan",
        "create",
        "pcb-a0",
        "--title",
        "PCB A0",
        "--created",
        "2026-06-27",
    )

    assert result.returncode == 0
    plan_path = tmp_path / "docs" / "plans" / "pcb-a0" / "plan.md"
    assert plan_path.exists()
    plan_text = plan_path.read_text(encoding="utf-8")
    assert 'id = "pcb-a0"' in plan_text
    assert "[[steps]]" in plan_text
    assert 'id = "work"' in plan_text
    assert 'id = "design-doc-intent-audit"' in plan_text
    assert 'id = "test-runtime-impact-audit"' in plan_text
    assert 'id = "external-review"' in plan_text
    assert "[[exit_criteria]]" in plan_text
    assert 'title = "Focused signoff passes"' in plan_text
    assert 'title = "Audit design docs, ADRs, and requirements against implementation"' in plan_text
    assert 'title = "Audit new test runtime impact"' in plan_text
    assert 'title = "Design docs, ADRs, and requirements match implementation"' in plan_text
    assert 'title = "New tests are listed and runtime impact is reviewed"' in plan_text
    assert 'title = "Independent external review is complete"' in plan_text
    audit = run_cli(tmp_path, "audit", "--scope", "docs.plans")
    assert audit.returncode == 0
    assert "1 plan(s)" in audit.stdout


def test_plan_status_updates_front_matter(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    create_plan(tmp_path)

    result = run_cli(tmp_path, "plan", "status", "pcb-a0", "blocked")

    assert result.returncode == 0
    shown = run_cli(tmp_path, "plan", "show", "pcb-a0")
    assert shown.returncode == 0
    assert "Status: blocked" in shown.stdout


def test_plan_step_add_and_status_update(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    create_plan(tmp_path)

    first = run_cli(
        tmp_path,
        "plan",
        "step",
        "add",
        "pcb-a0",
        "audit",
        "--title",
        "Audit old plans",
        "--status",
        "active",
    )
    second = run_cli(
        tmp_path,
        "plan",
        "step",
        "add",
        "pcb-a0",
        "release",
        "--title",
        "Release dev standard",
        "--depends-on",
        "audit",
    )
    status = run_cli(tmp_path, "plan", "step", "status", "pcb-a0", "audit", "done")

    assert first.returncode == second.returncode == status.returncode == 0
    shown = run_cli(tmp_path, "plan", "show", "pcb-a0")
    assert shown.returncode == 0
    assert "audit [done] Audit old plans" in shown.stdout
    assert "release [pending] Release dev standard depends_on=audit" in shown.stdout
    audit = run_cli(tmp_path, "audit", "--scope", "docs.plans")
    assert audit.returncode == 0


def test_plan_step_list_json_exposes_step_ids(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    create_plan(tmp_path)

    result = run_cli(tmp_path, "plan", "step", "list", "pcb-a0", "--format", "json")

    assert result.returncode == 0
    payload = json.loads(result.stdout)
    assert payload["plan_id"] == "pcb-a0"
    assert payload["steps"][0]["id"] == "work"


def test_log_create_writes_attached_log(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    create_plan(tmp_path)

    result = run_cli(
        tmp_path,
        "log",
        "create",
        "pcb-a0",
        "work",
        "--id",
        "pcb-a0-log",
        "--created",
        "2026-06-27T12:00:00-04:00",
        "--body",
        "Created the cleanup log.",
    )

    assert result.returncode == 0
    listed = run_cli(tmp_path, "log", "list", "pcb-a0", "--format", "json")
    assert listed.returncode == 0
    payload = json.loads(listed.stdout)
    assert payload["logs"][0]["id"] == "pcb-a0-log"
    assert payload["logs"][0]["step_id"] == "work"
    assert payload["logs"][0]["body"] == "# Log: work\n\nCreated the cleanup log."


def test_log_create_reads_body_file(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    create_plan(tmp_path)
    body_path = tmp_path / "body.md"
    body_path.write_text("Longer log body from a file.\n", encoding="utf-8")

    result = run_cli(
        tmp_path,
        "log",
        "create",
        "pcb-a0",
        "work",
        "--id",
        "pcb-a0-file-log",
        "--created",
        "2026-06-27T12:00:00-04:00",
        "--body-file",
        str(body_path),
    )

    assert result.returncode == 0
    shown = run_cli(tmp_path, "log", "show", "pcb-a0-file-log", "--format", "json")
    assert shown.returncode == 0
    payload = json.loads(shown.stdout)
    assert payload["body"] == "# Log: work\n\nLonger log body from a file."


def test_log_create_help_documents_body_file_for_long_entries(tmp_path: Path) -> None:
    result = run_cli(tmp_path, "log", "create", "--help")

    assert result.returncode == 0
    assert "--body-file" in result.stdout
    assert "longer Markdown" in result.stdout
    assert "command-line length" in result.stdout


def test_log_create_rejects_unknown_step(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    create_plan(tmp_path)

    result = run_cli(
        tmp_path,
        "log",
        "create",
        "pcb-a0",
        "missing",
        "--body",
        "Created the cleanup log.",
    )

    assert result.returncode == 1
    assert "step not found: missing" in result.stdout


def test_a_broken_plan_file_does_not_block_other_plans(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    write_file(tmp_path / "docs" / "plans" / "old-plan.md", "# Missing front matter\n")

    result = run_cli(
        tmp_path,
        "plan",
        "create",
        "pcb-a0",
        "--title",
        "PCB A0",
        "--created",
        "2026-06-27",
    )

    assert result.returncode == 0
    assert (tmp_path / "docs" / "plans" / "pcb-a0" / "plan.md").exists()
    assert "old-plan.md: missing TOML front matter" in result.stderr


def test_plan_status_rejects_pending_plan_with_active_step(tmp_path: Path) -> None:
    write_plan_config(tmp_path)
    create_plan(tmp_path)
    active_step = run_cli(
        tmp_path,
        "plan",
        "step",
        "add",
        "pcb-a0",
        "audit",
        "--title",
        "Audit old plans",
        "--status",
        "active",
    )

    result = run_cli(tmp_path, "plan", "status", "pcb-a0", "pending")

    assert active_step.returncode == 0
    assert result.returncode == 1
    assert "pending plans cannot have active steps" in result.stdout


def test_plan_create_rejects_missing_plan_dependency(tmp_path: Path) -> None:
    write_plan_config(tmp_path)

    result = run_cli(
        tmp_path,
        "plan",
        "create",
        "pcb-a0",
        "--title",
        "PCB A0",
        "--created",
        "2026-06-27",
        "--depends-on",
        "missing-plan",
    )

    assert result.returncode == 1
    assert "missing plan dependency target(s): missing-plan" in result.stdout


def create_plan(root: Path) -> None:
    result = run_cli(
        root,
        "plan",
        "create",
        "pcb-a0",
        "--title",
        "PCB A0",
        "--created",
        "2026-06-27",
    )
    assert result.returncode == 0


def run_cli(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wn_dev_std", *args],
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
    )


def write_plan_config(root: Path) -> None:
    write_file(
        root / "wn-dev-std.toml",
        standard_config(
            extra="""
            [documentation.plans]
            roots = ["docs/plans"]
            """,
        ),
    )


def write_file(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
