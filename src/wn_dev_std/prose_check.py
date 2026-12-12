"""Plain-language warnings for documentation written for people.

The check looks for process words that make docs hard to read, such as "gate",
"provenance" and "oracle", and suggests an everyday word instead. It only warns:
whether a doc is pleasant to read is a judgment for a reviewer, and a word list
can only point at likely spots.
"""

from __future__ import annotations

import html
import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import cast

from wn_dev_std.audit_config import scope_is_selected
from wn_dev_std.checks_types import CheckResult

DEFAULT_PROSE_PATHS = ("README.md", "docs/**/*.md", "docs/**/*.html")

# Process words and the everyday words to use instead. Projects add, replace or
# allow words in [documentation.prose].
DEFAULT_PROSE_WORDS: Mapping[str, str] = {
    "gate": "check",
    "gates": "checks",
    "gated": "checked",
    "gating": "checking",
    "provenance": "where it came from",
    "oracle": "reference output",
    "oracles": "reference outputs",
    "load-bearing": "important",
    "governance": "rules",
    "governed": "covered by rules",
    "posture": "approach",
    "surface": "API or commands",
    "surfaces": "APIs or commands",
    "lane": "path or job",
    "lanes": "paths or jobs",
    "slice": "change or step",
    "slices": "changes or steps",
    "canonical": "standard",
    "authoritative": "official",
    "evidence": "results or proof",
    "materialize": "build",
    "materialized": "built",
    "disposition": "decision",
    "closeout": "finishing",
    "hygiene": "tidiness",
    "ledger": "list",
    "ssot": "the one place it is defined",
    "single source of truth": "the one place it is defined",
    "first-class": "built-in",
    "fail closed": "stop on error",
    "fail-closed": "stop on error",
    "leverage": "use",
    "holistic": "whole",
    "seamless": "smooth",
    "seamlessly": "smoothly",
    "delve": "look",
}

MAX_LISTED_FINDINGS = 20

_SKIPPED_DIR_NAMES = frozenset(
    {".git", ".venv", "node_modules", "dist", "build", "target", "__pycache__"}
)
_ALLOW_COMMENT = re.compile(r"<!--\s*dev-std:\s*allow\s+([^>]*?)\s*-->", re.IGNORECASE)
_HTML_MASKS = (
    re.compile(r"<!--.*?-->", re.DOTALL),
    re.compile(r"<(script|style|pre|code)\b[^>]*>.*?</\1\s*>", re.DOTALL | re.IGNORECASE),
    re.compile(r"<[^>]+>", re.DOTALL),
)
_MARKDOWN_MASKS = (
    re.compile(r"\A\+\+\+.*?^\+\+\+", re.DOTALL | re.MULTILINE),
    re.compile(r"\A---\n.*?^---", re.DOTALL | re.MULTILINE),
    re.compile(r"<!--.*?-->", re.DOTALL),
    re.compile(r"^(```|~~~).*?^\1", re.DOTALL | re.MULTILINE),
    re.compile(r"`[^`\n]*`"),
    re.compile(r"\]\([^)\n]*\)"),
    re.compile(r"^\s*\|.*$", re.MULTILINE),
    re.compile(r"https?://\S+"),
)
_WORD = re.compile(r"[A-Za-z][A-Za-z'-]*")


@dataclass(frozen=True, slots=True)
class ProseFinding:
    """One process word found in a doc."""

    path: str
    line: int
    word: str
    suggestion: str


@dataclass(frozen=True, slots=True)
class ProseFileScore:
    """Process words per 1000 words for one doc."""

    path: str
    words: int
    findings: int

    @property
    def per_thousand(self) -> float:
        """Return findings per 1000 words."""
        return 1000.0 * self.findings / self.words if self.words else 0.0


@dataclass(frozen=True, slots=True)
class ProseReport:
    """Result of the plain-language check."""

    files: tuple[ProseFileScore, ...]
    findings: tuple[ProseFinding, ...]

    @property
    def detail(self) -> str:
        """Return a short human-readable summary with the first findings."""
        if not self.files:
            return "no docs matched [documentation.prose] paths"
        if not self.findings:
            return f"{len(self.files)} docs read; no process words found"
        flagged = [item for item in self.files if item.findings]
        worst = max(flagged, key=lambda item: item.per_thousand)
        lines = [
            f"{len(self.findings)} process words in {len(flagged)} of {len(self.files)} docs; "
            f"most in {worst.path} ({worst.per_thousand:.1f} per 1000 words). "
            "Plain words read better:"
        ]
        lines.extend(
            f"  {item.path}:{item.line}: {item.word!r} -> {item.suggestion}"
            for item in self.findings[:MAX_LISTED_FINDINGS]
        )
        hidden = len(self.findings) - MAX_LISTED_FINDINGS
        if hidden > 0:
            lines.append(f"  ... and {hidden} more")
        return "\n".join(lines)


def prose_audit_checks(
    root: Path,
    config: Mapping[str, object] | None,
    requested_scopes: Sequence[str],
) -> list[CheckResult]:
    """Return the warning-only docs.prose audit result when that scope is selected."""
    if not scope_is_selected("docs.prose", requested_scopes):
        return []
    report = check_prose(root, config)
    warning = bool(report.findings)
    return [CheckResult("docs.prose", True, report.detail, "docs.prose", warning=warning)]


def check_prose(root: Path, config: Mapping[str, object] | None) -> ProseReport:
    """Read the configured docs and report process words with plain replacements."""
    settings = _prose_settings(config)
    words = dict(DEFAULT_PROSE_WORDS)
    words.update(_string_mapping(settings.get("words")))
    for allowed in _string_list(settings.get("allow")):
        words.pop(allowed.lower(), None)
    patterns = _string_list(settings.get("paths")) or list(DEFAULT_PROSE_PATHS)
    skipped = tuple(_string_list(settings.get("ignore"))) + _plan_roots(config)

    scores: list[ProseFileScore] = []
    findings: list[ProseFinding] = []
    for path in _matching_files(root, patterns, skipped):
        relative = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8", errors="replace")
        file_findings, word_count = scan_text(relative, text, words)
        scores.append(ProseFileScore(relative, word_count, len(file_findings)))
        findings.extend(file_findings)
    return ProseReport(tuple(scores), tuple(findings))


def scan_text(
    relative_path: str,
    text: str,
    words: Mapping[str, str],
) -> tuple[list[ProseFinding], int]:
    """Return process-word findings and the readable word count for one doc."""
    file_words = {key.lower(): value for key, value in words.items()}
    for match in _ALLOW_COMMENT.finditer(text):
        for allowed in re.split(r"[,\s]+", match.group(1)):
            file_words.pop(allowed.lower(), None)
    readable = _readable_text(relative_path, text)
    findings = (
        [
            ProseFinding(
                relative_path,
                readable.count("\n", 0, match.start()) + 1,
                match.group(0),
                file_words[_normalize(match.group(0))],
            )
            for match in _word_pattern(file_words).finditer(readable)
        ]
        if file_words
        else []
    )
    return findings, len(_WORD.findall(readable))


def _readable_text(relative_path: str, text: str) -> str:
    """Blank out code, markup and links, keeping line numbers."""
    masks = _HTML_MASKS if relative_path.lower().endswith((".html", ".htm")) else _MARKDOWN_MASKS
    for mask in masks:
        text = mask.sub(_blank, text)
    return html.unescape(text)


def _blank(match: re.Match[str]) -> str:
    return re.sub(r"[^\n]", " ", match.group(0))


def _word_pattern(words: Mapping[str, str]) -> re.Pattern[str]:
    phrases = sorted(words, key=len, reverse=True)
    alternatives = "|".join(r"\s+".join(map(re.escape, item.split())) for item in phrases)
    return re.compile(rf"(?<![A-Za-z-])(?:{alternatives})(?![A-Za-z-])", re.IGNORECASE)


def _normalize(found: str) -> str:
    return " ".join(found.lower().split())


def _matching_files(root: Path, patterns: Sequence[str], skipped: Sequence[str]) -> list[Path]:
    skipped_prefixes = tuple(item.strip("/").replace("\\", "/") + "/" for item in skipped)
    found: dict[str, Path] = {}
    for pattern in patterns:
        for path in root.glob(pattern):
            relative = path.relative_to(root).as_posix()
            if not path.is_file() or relative.startswith(skipped_prefixes):
                continue
            if any(part in _SKIPPED_DIR_NAMES for part in path.relative_to(root).parts):
                continue
            found[relative] = path
    return [found[key] for key in sorted(found)]


def _prose_settings(config: Mapping[str, object] | None) -> Mapping[str, object]:
    documentation = config.get("documentation") if config else None
    if not isinstance(documentation, dict):
        return {}
    prose = cast(Mapping[str, object], documentation).get("prose")
    return cast(Mapping[str, object], prose) if isinstance(prose, dict) else {}


def _plan_roots(config: Mapping[str, object] | None) -> tuple[str, ...]:
    documentation = config.get("documentation") if config else None
    if not isinstance(documentation, dict):
        return ("docs/plans",)
    plans = cast(Mapping[str, object], documentation).get("plans")
    roots = (
        _string_list(cast(Mapping[str, object], plans).get("roots"))
        if isinstance(plans, dict)
        else []
    )
    return tuple(roots) or ("docs/plans",)


def _string_list(value: object) -> list[str]:
    if not isinstance(value, list):
        return []
    return [item for item in cast(list[object], value) if isinstance(item, str) and item.strip()]


def _string_mapping(value: object) -> dict[str, str]:
    if not isinstance(value, dict):
        return {}
    return {
        str(key).lower(): item
        for key, item in cast(dict[object, object], value).items()
        if isinstance(item, str) and item.strip()
    }
