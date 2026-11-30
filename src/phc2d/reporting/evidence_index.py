"""Build the inverse results table from authored evidence and planning links.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import html
import os
import re
import stat
import tempfile
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit

from phc2d.reporting.docs_audit import markdown_anchors, markdown_front_matter


_START = "<!-- evidence-index:start -->"
_END = "<!-- evidence-index:end -->"
_RECORD_ID = re.compile(r"^EXP-INV-\d{3}(?![A-Za-z0-9])")
_LINK = re.compile(
    r"""(?<!!)\[[^]\n]*\]\(\s*(?:<([^>\n]+)>|([^\s)]+))(?:\s+["'][^)\n]*["'])?\s*\)"""
)
_CLOSED = re.compile(r"^\s*[-*+]\s+\[[xX]\]\s")
_FENCE = re.compile(r"^\s*([\x60~]{3,})")


@dataclass(frozen=True)
class Record:
    page: Path
    identifier: str
    title: str
    summary: str
    day: date
    level: str = ""
    status: str = ""
    sync: str = ""
    plan: Path | None = None
    anchor: str = ""


def _field(metadata: dict[str, object], key: str, page: Path) -> str:
    value = metadata.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{page}: missing or invalid {key}")
    return value.strip()


def _local_target(base: Path, href: str, boundary: Path) -> tuple[Path, str] | None:
    url = urlsplit(href)
    raw = unquote(url.path)
    if (
        url.scheme
        or url.netloc
        or url.query
        or not raw
        or raw.startswith(("/", "\\"))
        or "\\" in raw
    ):
        return None
    path = (base / raw).resolve()
    if not path.is_relative_to(boundary) or path.suffix != ".md" or not path.is_file():
        return None
    return path, unquote(url.fragment)


def _records(root: Path, domain_dir: Path) -> tuple[list[Record], list[Record]]:
    evidence = []
    references = []
    for folder in (domain_dir / "evidence", root / "docs/results/inverse", root / "docs/结果"):
        for page in sorted(folder.rglob("*.md")):
            name_id = _RECORD_ID.match(page.stem)
            data = markdown_front_matter(page.read_text(encoding="utf-8-sig"))
            if data is None:
                if name_id or folder == domain_dir / "evidence":
                    raise ValueError(f"{page}: invalid YAML front matter")
                continue
            kind = data.get("page_type")
            if kind not in {"reference", "evidence"}:
                continue
            identifier = str(data.get("experiment_id") or (name_id.group() if name_id else ""))
            if not _RECORD_ID.fullmatch(identifier):
                if name_id or (folder == domain_dir / "evidence" and kind == "evidence"):
                    raise ValueError(f"{page}: expected an EXP-INV experiment_id")
                continue
            if name_id and name_id.group() != identifier:
                raise ValueError(f"{page}: filename and experiment_id disagree")
            title = _field(data, "title", page)
            summary = _field(data, "summary", page)
            date_key = "evidence_date" if kind == "evidence" else "last_reviewed"
            try:
                day = date.fromisoformat(str(data.get(date_key)))
            except ValueError as error:
                raise ValueError(f"{page}: invalid {date_key}") from error
            if kind == "reference":
                references.append(Record(page, identifier, title, summary, day))
                continue
            sync = _field(data, "planning_sync", page)
            if sync not in {"pending", "completed"}:
                raise ValueError(f"{page}: planning_sync must be pending or completed")
            href = _field(data, "planning_ref", page)
            target = _local_target(root, href, domain_dir / "planning")
            if target is None:
                raise ValueError(f"{page}: invalid planning_ref {href}")
            plan, anchor = target
            if anchor and anchor not in markdown_anchors(plan.read_text(encoding="utf-8-sig"))[0]:
                raise ValueError(f"{page}: missing planning_ref anchor {href}")
            evidence.append(
                Record(
                    page=page,
                    identifier=identifier,
                    title=title,
                    summary=summary,
                    day=day,
                    level=_field(data, "evidence_level", page),
                    status=_field(data, "evidence_status", page),
                    sync=sync,
                    plan=plan,
                    anchor=anchor,
                )
            )
    return evidence, references


def _prose_lines(text: str) -> Iterator[str]:
    """Yield Markdown prose without fenced samples, HTML comments or inline code."""
    fence = ""
    for line in re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL).splitlines():
        match = _FENCE.match(line)
        if match and len(set(match[1])) == 1:
            if not fence:
                fence = match[1]
                continue
            if match[1].startswith(fence) and not line[match.end() :].strip():
                fence = ""
                continue
        if not fence:
            yield re.sub(r"(\x60+).*?\1", "", line)


def _validate_planning(domain_dir: Path) -> None:
    # A data or physics result can also settle a task on the inverse roadmap.
    evidence_anchors: dict[Path, set[str] | None] = {}
    for plan in (domain_dir / "planning").rglob("*.md"):
        for line in _prose_lines(plan.read_text(encoding="utf-8-sig")):
            if not _CLOSED.match(line):
                continue
            has_evidence = False
            for match in _LINK.finditer(line):
                target = _local_target(plan.parent, match[1] or match[2], domain_dir.parent)
                if target is None:
                    continue
                page, anchor = target
                if page not in evidence_anchors:
                    text = page.read_text(encoding="utf-8-sig")
                    metadata = markdown_front_matter(text) or {}
                    evidence_anchors[page] = (
                        markdown_anchors(text)[0] if metadata.get("page_type") == "evidence" else None
                    )
                anchors = evidence_anchors[page]
                if anchors is None:
                    continue
                if anchor and anchor not in anchors:
                    raise ValueError(f"{plan}: missing evidence anchor {page.name}#{anchor}")
                has_evidence = True
            if not has_evidence:
                raise ValueError(
                    f"{plan}: closed TODO needs an evidence link on its line: {line.strip()}"
                )


def _cell(value: str) -> str:
    cell = html.escape(" ".join(value.split()), quote=False)
    return cell.replace("|", "&#124;").replace("[", "&#91;").replace("]", "&#93;")


def _href(base: Path, target: Path, anchor: str = "") -> str:
    # Keep Chinese filenames readable in GitHub's raw Markdown view.
    path = Path(os.path.relpath(target, base)).as_posix()
    url = re.sub(r"[\s()#?%<>|\[\]]", lambda match: quote(match[0], safe=""), path)
    return url + ("#" + quote(anchor) if anchor else "")


def _table(output: Path, records: list[Record], *, reference: bool = False) -> list[str]:
    headers = [
        "审阅日期" if reference else "证据日期",
        "实验与记录",
        "摘要" if reference else "结论",
    ]
    if not reference:
        headers += ["证据层级与状态", "规划同步"]
    lines = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    for record in sorted(records, key=lambda row: (int(row.identifier.rsplit('-', 1)[1]), row.day, row.page.as_posix())):
        label = (
            record.title
            if record.identifier in record.title
            else f"{record.identifier} {record.title}"
        )
        cells = [
            record.day.isoformat(),
            f"[{_cell(label)}]({_href(output.parent, record.page)})",
            _cell(record.summary),
        ]
        if record.plan is not None:
            cells += [
                f"{record.level} / {record.status}",
                f"[{record.sync}]({_href(output.parent, record.plan, record.anchor)})",
            ]
        lines.append("| " + " | ".join(cells) + " |")
    caption = "预检与参考" if reference else "全部实验记录"
    return [
        '<details markdown="1">',
        f"<summary>{caption}（{len(records)} 条）</summary>",
        "",
        *lines,
        "",
        "</details>",
    ]


def _atomic_replace(path: Path, original: bytes, updated: bytes) -> None:
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
    try:
        temporary.write_bytes(updated)
        temporary.chmod(stat.S_IMODE(path.stat().st_mode))
        if path.read_bytes() != original:
            raise ValueError(f"{path}: page changed during index generation, retry")
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def update_evidence_index(repo_root: Path, domain: str, *, check: bool = False) -> str:
    """Validate inverse records and update only the delimited Markdown tables."""
    if domain != "inverse":
        raise ValueError(f"Unsupported evidence domain: {domain}")
    root = repo_root.resolve()
    domain_dir = root / "docs" / domain
    output = domain_dir / "results.md"
    original = output.read_bytes()
    text = original.decode("utf-8")
    pattern = rf"^{re.escape(_START)}(\r?\n).*?^{re.escape(_END)}(?=\r?$)"
    block = re.search(pattern, text, re.MULTILINE | re.DOTALL)
    if text.count(_START) != 1 or text.count(_END) != 1 or block is None:
        raise ValueError(
            f"{output}: expected one ordered pair of evidence-index markers on separate lines"
        )
    evidence, references = _records(root, domain_dir)
    _validate_planning(domain_dir)
    lines = [_START, "", *_table(output, evidence), ""]
    if references:
        lines += [*_table(output, references, reference=True), ""]
    lines.append(_END)
    updated = text[: block.start()] + block[1].join(lines) + text[block.end() :]
    if updated != text:
        if check:
            raise ValueError(
                f"{output}: stale evidence index; run phc2d report evidence-index --domain {domain}"
            )
        _atomic_replace(output, original, updated.encode("utf-8"))
    return f"{output.relative_to(root).as_posix()}: {len(evidence)} evidence, {len(references)} reference"
