"""Audit phc2d documentation links, reachability, anchors, and entry metadata.

Author: fangtoast
Email: fangtoast@foxmail.com
Copyright (c) 2026 fangtoast. All rights reserved.
"""

from __future__ import annotations

import re
import subprocess
from collections import Counter
from collections import deque
from itertools import chain
from collections.abc import Sequence
from pathlib import Path
from urllib.parse import unquote

import yaml
from pathspec import GitIgnoreSpec


_MARKDOWN_LINK = re.compile(r"!?\[[^\]]*]\(([^)]+)\)")
_REFERENCE_DEFINITION = re.compile(r"^\s{0,3}\[[^\]\n]+\]:\s*(<[^>\n]+>|\S+)", re.MULTILINE)
_EXPLICIT_ANCHOR = re.compile(r"<a\s+(?:id|name)=[\"']([^\"']+)[\"'][^>]*>", re.IGNORECASE)
_HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.MULTILINE)
_HEADING_ID = re.compile(r"\s+\{\s*#([^\s}]+)(?:\s+[^}]*)?\}$")
_LOCAL_ABSOLUTE_PATH = re.compile(r"(?:\b[A-Za-z]:[\\/]|/mnt/[A-Za-z]/)")
_EXTERNAL_PREFIXES = ("http://", "https://", "mailto:", "tel:", "data:")
_ARTIFACT_NAMESPACES = ("data/", "runs/", "checkpoints/")
_ENTRY_METADATA = ("Status", "Audience", "Owner", "Last reviewed", "Reading time")
_ENTRY_METADATA_EXEMPT = frozenset({"README.md"})
_DEFAULT_ENTRY_DOCUMENTS = (
    "README.md",
    "PROJECT_MAP.md",
    "docs/README.md",
    "docs/getting-started.md",
    "docs/reproducibility.md",
    "docs/collaboration.md",
)
_EXCLUDED_PREFIXES = ("manuscript/", "runs/")
_FRONT_MATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
_PYTHON_YAML_TAG = re.compile(r"!!python/name:[^\s]+")
_DOCS_METADATA = (
    "title",
    "summary",
    "page_type",
    "status",
    "audience",
    "owner",
    "last_reviewed",
    "reading_time",
    "primary_layer",
)
_PAGE_TYPES = frozenset(
    {
        "landing",
        "tutorial",
        "how-to",
        "explanation",
        "reference",
        "evidence",
        "plan",
        "archive",
        "asset-index",
    }
)
_DOCUMENT_STATUSES = frozenset({"draft", "reviewed", "canonical", "historical", "superseded"})
_RESULT_METADATA = (
    "dataset_scope",
    "evidence_level",
    "evidence_status",
    "validation_backend",
    "source_artifacts",
)
_EVIDENCE_LEVELS = frozenset(
    {"data_acceptance", "surrogate_held_out", "solver_replay", "physical_validation"}
)
_EVIDENCE_STATUSES = frozenset({"completed", "pilot", "blocked", "historical"})
_VALIDATION_BACKENDS = frozenset(
    {"surrogate_only", "wsl_mpb", "wsl_meep", "mixed", "not_applicable"}
)
_PLAN_METADATA = (
    "plan_state",
    "effective_date",
    "superseded_by",
    "related_results",
)
_PLAN_STATES = frozenset({"active", "completed", "superseded", "reference"})


def _github_slug(value: str) -> str:
    text = re.sub(r"<[^>]+>", "", value).strip().lower()
    text = re.sub(r"[`*_~]", "", text)
    text = re.sub(r"[^\w\-\s\u4e00-\u9fff]", "", text)
    return re.sub(r"[\s\-]+", "-", text).strip("-")


def markdown_anchors(text: str) -> tuple[set[str], list[str]]:
    """Return the recognized anchor names and any duplicate explicit names."""
    explicit = _EXPLICIT_ANCHOR.findall(text)
    headings = set()
    for title in _HEADING.findall(text):
        # MkDocs attr_list permits explicit Unicode and numeric IDs on headings.
        if identifier := _HEADING_ID.search(title):
            explicit.append(identifier.group(1))
            title = title[:identifier.start()]
        headings.add(_github_slug(title))
    duplicates = sorted({value for value in explicit if explicit.count(value) > 1})
    return set(explicit) | {value for value in headings if value}, duplicates


def _link_target(raw: str) -> tuple[str, str]:
    value = raw.strip().split(maxsplit=1)[0].strip("<>")
    value = unquote(value)
    if "#" not in value:
        return value, ""
    path, fragment = value.split("#", 1)
    return path, fragment


def _tracked_markdown(repo_root: Path) -> list[str]:
    try:
        result = subprocess.run(
            ["git", "ls-files", "-z", "--", "*.md"],
            cwd=repo_root,
            check=True,
            capture_output=True,
        )
        values = result.stdout.decode("utf-8").split("\0")
        return sorted(value.replace("\\", "/") for value in values if value)
    except (OSError, subprocess.CalledProcessError, UnicodeDecodeError):
        return sorted(path.relative_to(repo_root).as_posix() for path in repo_root.rglob("*.md"))


def _is_artifact_path(relative: str) -> bool:
    normalized = relative.replace("\\", "/").lstrip("./")
    return normalized.startswith(_ARTIFACT_NAMESPACES)


def markdown_front_matter(text: str) -> dict[str, object] | None:
    """Read a page's YAML mapping, or return None for invalid or absent metadata."""
    match = _FRONT_MATTER.search(text)
    if match is None:
        return None
    try:
        value = yaml.safe_load(match.group(1))
    except yaml.YAMLError:
        return None
    return value if isinstance(value, dict) else None


def _mkdocs_contract(text: str) -> dict[str, object]:
    """Load declarative MkDocs fields without constructing Python YAML tags."""

    sanitized = _PYTHON_YAML_TAG.sub('"__python_name__"', text)
    value = yaml.safe_load(sanitized) or {}
    return value if isinstance(value, dict) else {}


def _flatten_nav(value: object) -> set[str]:
    paths: set[str] = set()
    if isinstance(value, str):
        if value.endswith(".md"):
            paths.add(value.replace("\\", "/"))
    elif isinstance(value, list):
        for item in value:
            paths.update(_flatten_nav(item))
    elif isinstance(value, dict):
        for item in value.values():
            paths.update(_flatten_nav(item))
    return paths


def _patterns(value: object) -> list[str]:
    if isinstance(value, str):
        return [
            line.strip()
            for line in value.splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        ]
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    return []


def _reachable_pages(graph: dict[str, set[str]], roots: Sequence[str], allowed: set[str]) -> set[str]:
    reachable: set[str] = set()
    queue = deque(roots)
    while queue:
        current = queue.popleft()
        if current not in allowed or current in reachable:
            continue
        reachable.add(current)
        queue.extend(graph[current] - reachable)
    return reachable


def audit_documentation(
    *,
    repo_root: str | Path,
    root_path: str | Path = "README.md",
    tracked_markdown: Sequence[str | Path] | None = None,
    entry_documents: Sequence[str | Path] = _DEFAULT_ENTRY_DOCUMENTS,
    mkdocs_config: str | Path = "mkdocs.yml",
) -> dict[str, object]:
    """Return a read-only documentation graph and entry-contract audit."""

    repo = Path(repo_root).resolve()
    root_rel = Path(root_path).as_posix()
    tracked = {
        Path(value).as_posix()
        for value in (tracked_markdown if tracked_markdown is not None else _tracked_markdown(repo))
    }
    active = {value for value in tracked if not value.startswith(_EXCLUDED_PREFIXES)}
    failures: list[str] = []
    broken_links: list[dict[str, str]] = []
    missing_anchors: list[dict[str, str]] = []
    duplicate_anchors: dict[str, list[str]] = {}
    external_artifact_links: list[dict[str, str]] = []
    graph: dict[str, set[str]] = {value: set() for value in active}
    anchor_cache: dict[str, set[str]] = {}

    for relative in sorted(active):
        path = repo / relative
        if not path.is_file():
            failures.append(f"tracked Markdown is missing: {relative}")
            continue
        text = path.read_text(encoding="utf-8")
        anchor_cache[relative], duplicates = markdown_anchors(text)
        if duplicates:
            duplicate_anchors[relative] = duplicates
            failures.append(f"duplicate explicit anchors in {relative}: {duplicates}")
        for match in chain(_MARKDOWN_LINK.finditer(text), _REFERENCE_DEFINITION.finditer(text)):
            raw_path, fragment = _link_target(match.group(1))
            if not raw_path and not fragment:
                continue
            if raw_path.startswith(_EXTERNAL_PREFIXES):
                continue
            target = (path.parent / raw_path).resolve() if raw_path else path.resolve()
            try:
                target_rel = target.relative_to(repo).as_posix()
            except ValueError:
                target_rel = target.as_posix()
            if _is_artifact_path(target_rel) and not target.exists():
                external_artifact_links.append({"source": relative, "target": target_rel})
                continue
            if not target.exists():
                row = {"source": relative, "target": target_rel}
                broken_links.append(row)
                failures.append(f"broken local link: {relative} -> {target_rel}")
                continue
            if target.suffix.lower() == ".md" and target_rel in active:
                graph[relative].add(target_rel)
                # Same-page heading slugs are renderer-specific in older Chinese documents.
                # Cross-file fragments must use stable anchors and are checked strictly.
                if fragment and target_rel != relative:
                    if target_rel not in anchor_cache:
                        target_text = target.read_text(encoding="utf-8")
                        anchor_cache[target_rel], _ = markdown_anchors(target_text)
                    if fragment not in anchor_cache[target_rel]:
                        row = {"source": relative, "target": target_rel, "anchor": fragment}
                        missing_anchors.append(row)
                        failures.append(
                            f"missing Markdown anchor: {relative} -> {target_rel}#{fragment}"
                        )

    reachable = _reachable_pages(graph, [root_rel], active)
    orphan_documents = sorted(active - reachable)
    for relative in orphan_documents:
        failures.append(f"unreachable tracked Markdown: {relative}")

    metadata_failures: dict[str, list[str]] = {}
    absolute_path_failures: list[str] = []
    for value in entry_documents:
        relative = Path(value).as_posix()
        path = repo / relative
        if not path.is_file():
            metadata_failures[relative] = list(_ENTRY_METADATA)
            failures.append(f"required entry document is missing: {relative}")
            continue
        text = path.read_text(encoding="utf-8")
        if relative not in _ENTRY_METADATA_EXEMPT and markdown_front_matter(text) is None:
            missing = [field for field in _ENTRY_METADATA if field not in text]
            if missing:
                metadata_failures[relative] = missing
                failures.append(f"entry metadata missing in {relative}: {missing}")
        if _LOCAL_ABSOLUTE_PATH.search(text):
            absolute_path_failures.append(relative)
            failures.append(f"entry document contains a local absolute path: {relative}")

    front_matter_failures: dict[str, list[str]] = {}
    page_type_counts: Counter[str] = Counter()
    docs_pages = sorted(value for value in active if value.startswith("docs/") and value.endswith(".md"))
    for relative in docs_pages:
        text = (repo / relative).read_text(encoding="utf-8")
        metadata = markdown_front_matter(text)
        if metadata is None:
            front_matter_failures[relative] = ["valid YAML front matter"]
            failures.append(f"documentation front matter missing or invalid: {relative}")
            continue
        missing = [field for field in _DOCS_METADATA if not metadata.get(field)]
        page_type = str(metadata.get("page_type", ""))
        status = str(metadata.get("status", ""))
        if page_type and page_type not in _PAGE_TYPES:
            missing.append(f"page_type in {sorted(_PAGE_TYPES)}")
        if status and status not in _DOCUMENT_STATUSES:
            missing.append(f"status in {sorted(_DOCUMENT_STATUSES)}")
        if page_type in {"evidence", "archive"}:
            for field in ("evidence_date", "evidence_scope"):
                if not metadata.get(field):
                    missing.append(field)
        if page_type == "evidence":
            for field in _RESULT_METADATA:
                if not metadata.get(field):
                    missing.append(field)
            evidence_level = str(metadata.get("evidence_level", ""))
            evidence_status = str(metadata.get("evidence_status", ""))
            validation_backend = str(metadata.get("validation_backend", ""))
            if evidence_level and evidence_level not in _EVIDENCE_LEVELS:
                missing.append(f"evidence_level in {sorted(_EVIDENCE_LEVELS)}")
            if evidence_status and evidence_status not in _EVIDENCE_STATUSES:
                missing.append(f"evidence_status in {sorted(_EVIDENCE_STATUSES)}")
            if validation_backend and validation_backend not in _VALIDATION_BACKENDS:
                missing.append(f"validation_backend in {sorted(_VALIDATION_BACKENDS)}")
        if page_type == "plan":
            for field in _PLAN_METADATA:
                if field not in metadata:
                    missing.append(field)
            plan_state = str(metadata.get("plan_state", ""))
            if not metadata.get("effective_date"):
                missing.append("effective_date")
            if plan_state not in _PLAN_STATES:
                missing.append(f"plan_state in {sorted(_PLAN_STATES)}")
        if missing:
            front_matter_failures[relative] = missing
            failures.append(f"documentation front matter invalid in {relative}: {missing}")
        if page_type:
            page_type_counts[page_type] += 1

    mkdocs_rel = Path(mkdocs_config).as_posix()
    mkdocs_path = repo / mkdocs_rel
    navigated_documents: list[str] = []
    excluded_documents: list[str] = []
    linked_documents: list[str] = []
    site_orphans: list[str] = []
    hidden_documents: list[str] = []
    unlisted_documents: list[str] = []
    mkdocs_failures: list[str] = []
    if mkdocs_path.is_file():
        try:
            mkdocs_value = _mkdocs_contract(mkdocs_path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            mkdocs_value = {}
            mkdocs_failures.append(f"invalid YAML: {exc}")
        docs_dir = str(mkdocs_value.get("docs_dir", "docs")).strip("/\\")
        # MkDocs 1.6 applies exclude_docs (including its defaults), then draft_docs.
        exclude = GitIgnoreSpec.from_lines([".*", "/templates/", *_patterns(mkdocs_value.get("exclude_docs"))])
        drafts = GitIgnoreSpec.from_lines(_patterns(mkdocs_value.get("draft_docs")))
        published = set()
        for relative in sorted(active):
            if not relative.startswith(docs_dir + "/"):
                continue
            site_relative = relative[len(docs_dir) + 1:]
            if exclude.match_file(site_relative) or drafts.match_file(site_relative):
                excluded_documents.append(relative)
            else:
                published.add(relative)
        if "nav" in mkdocs_value:
            entries = {f"{docs_dir}/{path}" for path in _flatten_nav(mkdocs_value["nav"])}
            for missing in sorted(entries - published):
                mkdocs_failures.append(f"navigation entry is missing or excluded: {missing}")
        else:
            entries = published
        navigated_documents = sorted(published & entries)
        reachable_from_site = _reachable_pages(graph, navigated_documents, published)
        linked_documents = sorted(reachable_from_site - entries)
        site_orphans = sorted(published - reachable_from_site)
        # Keep historical report fields descriptive. Reachability determines failure.
        old_exemptions = GitIgnoreSpec.from_lines(_patterns(mkdocs_value.get("not_in_nav")))
        for page in sorted(published - entries):
            if old_exemptions.match_file(page[len(docs_dir) + 1:]):
                hidden_documents.append(page)
            else:
                unlisted_documents.append(page)
        for missing in site_orphans:
            mkdocs_failures.append(f"published page unreachable from site navigation: {missing}")
        for message in mkdocs_failures:
            failures.append(f"MkDocs contract failure: {message}")

    return {
        "status": "pass" if not failures else "fail",
        "root": root_rel,
        "tracked_markdown_count": len(tracked),
        "active_markdown_count": len(active),
        "reachable_markdown_count": len(reachable),
        "broken_links": broken_links,
        "missing_anchors": missing_anchors,
        "duplicate_anchors": duplicate_anchors,
        "orphan_documents": orphan_documents,
        "entry_metadata_failures": metadata_failures,
        "entry_absolute_path_failures": absolute_path_failures,
        "external_artifact_links": external_artifact_links,
        "docs_markdown_count": len(docs_pages),
        "front_matter_failures": front_matter_failures,
        "page_type_counts": dict(sorted(page_type_counts.items())),
        "mkdocs_config": mkdocs_rel if mkdocs_path.is_file() else None,
        "navigated_documents": navigated_documents,
        "intentionally_hidden_documents": hidden_documents,
        "unnavigated_documents": unlisted_documents,
        "linked_documents": linked_documents,
        "excluded_documents": excluded_documents,
        "site_orphan_documents": site_orphans,
        "mkdocs_failures": mkdocs_failures,
        "failures": failures,
    }


__all__ = ["audit_documentation"]
