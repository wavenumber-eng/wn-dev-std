from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from config_fixtures import standard_config

from wn_dev_std.prose_check import DEFAULT_PROSE_WORDS, check_prose, scan_text


def test_markdown_words_are_found_outside_code_and_links() -> None:
    text = """# Tool

The release gate checks provenance.

```bash
gate --oracle
```

Run `gate` from [the gate docs](https://example.com/gate/oracle).
"""
    findings, _ = scan_text("docs/tool.md", text, DEFAULT_PROSE_WORDS)

    assert [(item.line, item.word, item.suggestion) for item in findings] == [
        (3, "gate", "check"),
        (3, "provenance", "where it came from"),
        (9, "gate", "check"),
    ]


def test_html_words_are_found_outside_code_and_markup() -> None:
    text = """<main data-gate="oracle">
  <p>A load-bearing step.</p>
  <pre>oracle</pre>
  <p>Use <code>lane</code> here.</p>
</main>
"""
    findings, _ = scan_text("docs/design/tool.html", text, DEFAULT_PROSE_WORDS)

    assert [(item.line, item.word) for item in findings] == [(2, "load-bearing")]


def test_phrases_and_case_are_matched() -> None:
    findings, _ = scan_text(
        "README.md",
        "The Single Source of\nTruth is Canonical.\n",
        DEFAULT_PROSE_WORDS,
    )

    assert [item.word.split()[0] for item in findings] == ["Single", "Canonical"]


def test_inline_comment_allows_words_in_one_doc() -> None:
    text = "<!-- dev-std: allow gate, gates -->\nThe gate driver has two gates and an oracle.\n"

    findings, _ = scan_text("docs/mosfet.md", text, DEFAULT_PROSE_WORDS)

    assert [item.word for item in findings] == ["oracle"]


def test_config_adds_and_allows_words(tmp_path: Path) -> None:
    write(tmp_path / "docs" / "guide.md", "Use the gate. Leverage the widget.\n")
    write(tmp_path / "docs" / "plans" / "p" / "plan.md", "A gate in a plan.\n")
    config = {
        "documentation": {
            "prose": {"allow": ["gate"], "words": {"widget": "part"}},
        }
    }

    report = check_prose(tmp_path, config)

    assert [item.word for item in report.findings] == ["Leverage", "widget"]
    assert [item.path for item in report.files] == ["docs/guide.md"]


def test_audit_reports_a_warning_without_failing(tmp_path: Path) -> None:
    write(tmp_path / "dev-std.toml", standard_config())
    write(tmp_path / "README.md", "# Tool\n\nThe release gate is load-bearing.\n")

    result = run_cli(tmp_path, "audit", "--scope", "docs.prose", "--format", "json")
    text = run_cli(tmp_path, "audit", "--scope", "docs.prose")

    payload = json.loads(result.stdout)
    prose = next(item for item in payload["checks"] if item["scope"] == "docs.prose")
    assert result.returncode == 0
    assert prose["passed"] is True
    assert prose["level"] == "warning"
    assert "README.md:3: 'gate' -> check" in text.stdout
    assert "[WARN] docs.prose" in text.stdout


def test_audit_passes_quietly_on_plain_docs(tmp_path: Path) -> None:
    write(tmp_path / "dev-std.toml", standard_config())
    write(tmp_path / "README.md", "# Tool\n\nThe tool reads boards and draws them.\n")

    result = run_cli(tmp_path, "audit", "--scope", "docs.prose")

    assert result.returncode == 0
    assert "[PASS] docs.prose: 1 docs read; no process words found" in result.stdout


def run_cli(cwd: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "wn_dev_std", *args],
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
    )


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
