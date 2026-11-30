"""Synchronize the current-results overview from the five domain result tables."""

from __future__ import annotations

import os
import re
from pathlib import Path

from phc2d.reporting.evidence_index import _atomic_replace

_DOMAINS = (
    ("正向", "forward"),
    ("逆向", "inverse"),
    ("数据", "data"),
    ("物理", "physics"),
    ("工程", "engineering"),
)
_START = "<!-- result-overview:start -->"
_END = "<!-- result-overview:end -->"
_LINK = re.compile(r"(?<!!)\[([^]\n]+)\]\(([^)\s]+)\)")


def update_result_overview(repo_root: Path, *, check: bool = False) -> str:
    """Copy the first curated conclusion from each domain to the overview."""
    root = repo_root.resolve()
    output = root / "docs/结果/README.md"
    original = output.read_bytes()
    text = original.decode("utf-8")
    pattern = rf"^{re.escape(_START)}\s*\n.*?^{re.escape(_END)}(?=\r?$)"
    block = re.search(pattern, text, re.MULTILINE | re.DOTALL)
    if text.count(_START) != 1 or text.count(_END) != 1 or block is None:
        raise ValueError(f"{output}: expected one ordered pair of overview markers")
    lines = [_START, "", "| 领域 | 结论与条件 | 比较或验收门 | 决定与证据 |", "|---|---|---|---|"]
    for label, domain in _DOMAINS:
        page = root / "docs" / domain / "results.md"
        source = page.read_text(encoding="utf-8")
        match = re.search(r"^\| 结论与条件 \| 比较或验收门 \| 决定与证据 \|\s*\n\|[-| ]+\|\s*\n(\|[^\n]+\|)", source, re.MULTILINE)
        if match is None:
            raise ValueError(f"{page}: missing conclusion table")
        row = match.group(1)
        def rebase(link: re.Match[str]) -> str:
            target = link.group(2)
            if "://" in target or target.startswith("#"):
                return link.group(0)
            path, separator, anchor = target.partition("#")
            relative = Path(os.path.relpath(page.parent / path, output.parent)).as_posix()
            return f"[{link.group(1)}]({relative}{separator}{anchor})"
        row = _LINK.sub(rebase, row)
        lines.append(f"| [{label}](../{domain}/results.md) " + row)
    lines.extend(["", _END])
    updated = text[:block.start()] + "\n".join(lines) + text[block.end():]
    if updated != text:
        if check:
            raise ValueError(f"{output}: stale result overview; run phc2d report result-overview")
        _atomic_replace(output, original, updated.encode("utf-8"))
    return f"{output.relative_to(root).as_posix()}: {len(_DOMAINS)} domains"
