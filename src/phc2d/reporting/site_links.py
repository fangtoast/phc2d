"""Adapt navigation, search and repository links for the standalone MkDocs site."""

from __future__ import annotations

from collections import Counter
from html import escape, unescape
import posixpath
import re
import subprocess
from pathlib import Path
from urllib.parse import quote, unquote, urljoin, urlsplit, urlunsplit
from xml.etree import ElementTree

from markdown.extensions import Extension
from markdown.extensions.toc import slugify_unicode
from markdown.treeprocessors import Treeprocessor
from mkdocs.exceptions import BuildError
from mkdocs.plugins import event_priority
from mkdocs.structure.files import File, Files, InclusionLevel
from mkdocs.structure.nav import Link


_LOCAL_EVIDENCE = {"runs", "data", "checkpoints", ".agent", ".codex_tmp"}
_SOURCE_TYPES = {".md", ".py", ".sh", ".toml", ".yaml", ".yml", ".json", ".txt"}
_SOURCE_ROOTS = {"experiments", "configs", "src", "scripts", "jobs", "tests"}
_SOURCE_CATALOGS = {"data/catalog.yaml", "data/README.md", "runs/README.md"}
_MAX_SOURCE_BYTES = 1024 * 1024


def on_nav(nav, config, files):
    """Use the reading sequence for the footer, independent of menu order."""
    path = config.extra.get("reading_path")
    if path is None:
        return
    pages = {page.file.src_uri: page for page in nav.pages}
    if not isinstance(path, list) or not path or path[0] != "index.md" or "index.md" not in pages:
        raise BuildError("extra.reading_path must begin with the homepage index.md")
    # MkDocs only detects a standalone index. The manual nests it in the introductory tab.
    nav.homepage = pages["index.md"]
    for page in nav.pages:
        page.previous_page = page.next_page = None
    used = set()
    for key in ("reading_path", "tutorial_path"):
        if key not in config.extra:
            continue
        sequence = config.extra[key]
        if not isinstance(sequence, list) or not sequence:
            raise BuildError(f"extra.{key} must be a non-empty list of Markdown paths")
        for uri in sequence:
            if not isinstance(uri, str) or uri not in pages:
                raise BuildError(f"extra.{key} entry {uri!r} must be a Markdown path in nav")
            if uri in used:
                raise BuildError(f"extra.{key} must not repeat pages across reading sequences: {uri}")
            used.add(uri)
        for current, following in zip(sequence, sequence[1:]):
            pages[current].next_page = pages[following]
            pages[following].previous_page = pages[current]
    lessons = config.extra.get("tutorial_path")
    if lessons:
        _include_cross_domain_lessons([pages[uri] for uri in lessons])


def _include_cross_domain_lessons(lessons):
    """List all lessons in the first lesson's group, keeping one owner for each page."""
    group = lessons[0].parent
    if not group:
        return
    # A link shows a lesson in the introduction without reparenting the real page
    # or duplicating it in nav.pages, the search index and the breadcrumbs.
    start = group.children.index(lessons[0])
    local = [child for child in group.children if child not in lessons]
    entries = []
    for lesson in lessons:
        if lesson.parent is group:
            entries.append(lesson)
        else:
            link = Link(lesson.title, lesson.url)
            link.parent = group
            entries.append(link)
    group.children = local[:start] + entries + local[start:]


def _make_script(markdown, page, files, config):
    """Export only the Python blocks in the runnable part of a tutorial."""
    name = page.meta.get("tutorial_script")
    if name is None:
        return
    if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_-]*\.py", name):
        raise BuildError(f"Invalid tutorial_script name in {page.file.src_uri}")
    uri = f"examples/{name}"
    if files.get_file_from_path(uri):
        raise BuildError(f"Duplicate tutorial download: {uri}")
    start, end = "<!-- tutorial:start -->", "<!-- tutorial:end -->"
    if start in markdown or end in markdown:
        if (markdown.count(start), markdown.count(end)) != (1, 1) or markdown.index(start) > markdown.index(end):
            raise BuildError(f"Invalid tutorial markers in {page.file.src_uri}")
        markdown = markdown.split(start, 1)[1].split(end, 1)[0]
    blocks = re.findall(r"^```python[ \t]*\n(.*?)^```[ \t]*$", markdown, re.M | re.S)
    if not blocks:
        raise BuildError(f"No Python example in {page.file.src_uri}")
    source = "\n\n".join(block.rstrip() for block in blocks) + "\n"
    try:
        compile(source, name, "exec")
    except SyntaxError as error:
        raise BuildError(f"Invalid Python in {page.file.src_uri}: {error}") from error
    files.append(File.generated(config, uri, content=source, inclusion=InclusionLevel.INCLUDED))


def _tutorial_links(page, nav, path):
    """Show the complete lesson list without inserting it into search or the article TOC."""
    pages = {item.file.src_uri: item for item in nav.pages}
    current = path.index(page.file.src_uri)
    lessons = []
    for i, uri in enumerate(path):
        item = pages[uri]
        title = escape(item.title)
        href = escape(item.file.url_relative_to(page.file))
        active = ' aria-current="page"' if i == current else ""
        lessons.append(f'<li><a href="{href}"{active}>{title}</a></li>')
    download = ""
    if name := page.meta.get("tutorial_script"):
        url = posixpath.relpath(f"examples/{name}", posixpath.dirname(page.file.url))
        download = f'<a href="{url}" download="{name}">下载示例 · {name}</a>'
    return (
        '<nav class="phc-lessons" aria-label="技术教程"><details>'
        f'<summary>技术教程　{current + 1} / {len(path)}</summary>'
        f'<ol>{"".join(lessons)}</ol></details>{download}</nav>'
    )


_REDIRECT = re.compile(r'<div\b[^>]*\bdata-phc-redirect\b[^>]*>\s*(?:<p>)?<a href="([^"]+)"')
_HEADING = re.compile(r'(<h[1-6]\b[^>]*>)(.*?)</h[1-6]>', re.DOTALL)
_ID = re.compile(r'\sid="([^"]+)"')


def _restore_aliases(html, requested):
    """Keep MkDocs' original IDs and attach old Unicode names to unique headings."""
    missing = requested.difference(_ID.findall(html))
    if not missing:
        return html
    # These two legacy fragments identify the migration notice and front matter.
    top = missing.intersection({"plan-moved", "-docsresultsinversemd"})
    headings = [
        (heading, slugify_unicode(unescape(re.sub(r"<[^>]*>", "", heading[2])), "-"))
        for heading in _HEADING.finditer(html)
    ]
    counts = Counter(slug for _, slug in headings)
    for heading, slug in reversed(headings):
        aliases = top.copy() if heading[1].startswith("<h1") else set()
        if slug in missing and counts[slug] == 1:
            aliases.add(slug)
        if aliases:
            offset = heading.end(1)
            anchors = "".join(f'<a id="{alias}"></a>' for alias in sorted(aliases))
            html = html[:offset] + anchors + html[offset:]
    return html


def on_env(env, config, files):
    """Resolve legacy bookmarks once both ends of each migration have rendered."""
    pages = {unquote(file.url): file.page for file in files.documentation_pages()}
    for uri, page in pages.items():
        if not page.content or "data-phc-redirect" not in page.content:
            continue
        match = _REDIRECT.search(page.content)
        if not match:
            continue
        # A compatibility page may list its own autogenerated H1 ID a second time.
        for identifier in re.findall(r'<h1 id="([^"]+)"', page.content):
            page.content = page.content.replace(f'<a id="{identifier}"></a>', "")
        target = pages.get(unquote(urlsplit(urljoin(uri, match[1])).path))
        if target and target.content:
            target.content = _restore_aliases(target.content, set(_ID.findall(page.content)))


def _set_search_priority(page, path):
    """Preserve editorial overrides and exact experiment titles in Material search."""
    meta = page.meta
    search = meta.setdefault("search", {})
    if search.get("exclude") or "boost" in search:
        return
    if (
        meta.get("status") in {"historical", "superseded"}
        or meta.get("page_type") == "archive"
        or meta.get("evidence_status") == "historical"
        or meta.get("plan_state") == "superseded"
    ):
        search["boost"] = 0.25
    elif page.file.src_uri in path:
        search["boost"] = 3
    elif page.parent and meta.get("page_type") in {"tutorial", "how-to", "explanation"}:
        search["boost"] = 2


# Both the older result collections and the newer domain folders are public URLs.
_DOMAINS = {
    "inverse": "逆向设计", "forward": "正向预测", "data": "数据建设",
    "physics": "物理与器件", "engineering": "工程维护",
}
_RESULT_FOLDERS = {"query": "forward", "data-provenance": "data", "field-physics": "physics"}
_EXPERIMENT_DOMAINS = {
    "INV": "inverse", "FWD": "forward", "QRY": "forward", "DAT": "data", "PHY": "physics",
}
_COLLECTIONS = {
    "参考": ("参考/README.md", "参考手册"),
    "方法": ("方法/README.md", "方法知识库"),
    "开始": ("概念/项目全景.md", "项目全景"),
    "概念": ("概念/项目全景.md", "项目全景"),
    "指南": ("概念/项目全景.md", "项目全景"),
    "results": ("results/README.md", "实验与证据库"),
    "reports": ("reports/README.md", "阶段报告与专题图集"),
    "planning": ("planning/README.md", "研究规划"),
}


def _return_destination(page):
    root, _, rest = page.file.src_uri.partition("/")
    domain = root
    if root == "results":
        folder = rest.partition("/")[0]
        domain = _RESULT_FOLDERS.get(folder, folder)
    if domain not in _DOMAINS:
        identifier = page.meta.get("experiment_id") or posixpath.basename(page.file.src_uri)
        if identifier.startswith("EXP-"):
            domain = _EXPERIMENT_DOMAINS.get(identifier.split("-")[1])
    if domain in _DOMAINS:
        return f"{domain}/results.md", f"{_DOMAINS[domain]}结论"
    return _COLLECTIONS.get(root, ("index.md", "首页"))


@event_priority(-50)
def on_page_context(context, page, config, nav):
    """Restore context on deep links after search has indexed the article itself."""
    lessons = config.extra.get("tutorial_path", [])
    if page.file.src_uri in lessons:
        page.content = _tutorial_links(page, nav, lessons) + page.content
    if not config.extra.get("reading_path") or page in nav.pages:
        return
    pages = {entry.file.src_uri: entry.file for entry in nav.pages}
    target, label = _return_destination(page)
    if target not in pages:
        target, label = "index.md", "首页"
    links = [(target, f"返回{label}"), ("结果/README.md", "研究索引")]
    anchors = [
        f'<a href="{pages[uri].url_relative_to(page.file)}">{title}</a>'
        for uri, title in links if uri in pages
    ]
    page.content = (
        '<nav class="phc-context" aria-label="返回所属章节">'
        + " · ".join(anchors) + "</nav>\n" + page.content
    )


class RepositoryLinks(Extension):
    def __init__(self, config, files: Files):
        super().__init__()
        self.config_site = config
        self.files = files
        self.root = Path(config.config_file_path).resolve().parent
        self.docs = Path(config.docs_dir).resolve().relative_to(self.root).as_posix()
        self.page_uri = ""
        self.tracked = set()
        try:
            index = subprocess.check_output(
                ["git", "ls-files", "-z"], cwd=self.root, stderr=subprocess.DEVNULL
            )
            self.tracked = set(index.decode("utf-8").split("\0"))
        except (OSError, subprocess.CalledProcessError):
            # A source archive without Git can still show checkout-relative paths.
            pass

    def extendMarkdown(self, md):
        # Inline links exist at 20; MkDocs resolves and validates their URLs at 0.
        md.treeprocessors.register(RepositoryLinkTree(md, self), "phc2d_repo_links", 6)

    def source_uri(self, relative: str, path: Path) -> str | None:
        root = relative.split("/")[0]
        if relative not in self.tracked or not path.is_file() or path.is_symlink():
            return None
        if root not in _SOURCE_ROOTS and relative not in _SOURCE_CATALOGS:
            return None
        if path.suffix.lower() not in _SOURCE_TYPES or path.stat().st_size > _MAX_SOURCE_BYTES:
            return None
        uri = f"repository-source/{relative}.txt"
        if self.files.get_file_from_path(uri) is None:
            self.files.append(File.generated(
                self.config_site, uri, abs_src_path=str(path), inclusion=InclusionLevel.INCLUDED
            ))
        return uri


class RepositoryLinkTree(Treeprocessor):
    def __init__(self, md, sources: RepositoryLinks):
        super().__init__(md)
        self.sources = sources

    def run(self, root):
        page_dir = posixpath.dirname(self.sources.page_uri)
        for element in root.iter():
            key = {"a": "href", "img": "src"}.get(element.tag)
            if key is None or key not in element.attrib:
                continue
            url = urlsplit(element.get(key))
            path = unquote(url.path)
            if url.scheme or url.netloc or not path or path.startswith(("/", "\\")):
                continue
            target = posixpath.normpath(posixpath.join(page_dir, path))
            relative = posixpath.normpath(posixpath.join(self.sources.docs, target))
            if relative == self.sources.docs + "/README.md" and self.sources.files.get_file_from_path("index.md"):
                # The repository Markdown index and the site homepage share index.html.
                readme = self.sources.files.get_file_from_path("README.md")
                if readme is None or readme.inclusion.is_excluded():
                    site_path = posixpath.relpath("index.md", page_dir)
                    element.set(key, urlunsplit(("", "", site_path, url.query, url.fragment)))
                continue
            if not (target == ".." or target.startswith("../")):
                continue
            if relative == ".." or relative.startswith("../"):
                continue
            if relative.startswith(self.sources.docs + "/"):
                site_uri = relative[len(self.sources.docs) + 1:]
            else:
                local = self.sources.root / relative
                # Leave unknown missing sources to MkDocs' normal broken-link check.
                if not local.resolve().is_relative_to(self.sources.root):
                    continue
                if not local.exists() and relative.split("/")[0] not in _LOCAL_EVIDENCE:
                    continue
                site_uri = self.sources.source_uri(relative, local)
                if site_uri is None or element.tag == "img" or url.fragment or url.query:
                    self.show_path(element, relative + urlunsplit(("", "", "", url.query, url.fragment)))
                    continue
            site_path = quote(posixpath.relpath(site_uri, page_dir), safe="/")
            element.set(key, urlunsplit(("", "", site_path, url.query, url.fragment)))

    @staticmethod
    def show_path(element, path: str):
        if element.tag == "img":
            element.text = element.get("alt", "")
        element.tag = "span"
        element.attrib.clear()
        suffix = ElementTree.SubElement(element, "small")
        suffix.text = "（仓库路径 "
        ElementTree.SubElement(suffix, "code").text = path
        suffix[-1].tail = "）"


def on_files(files, config):
    # MkDocs serve can rebuild the same configuration after files change.
    config.markdown_extensions = [
        ext for ext in config.markdown_extensions if not isinstance(ext, RepositoryLinks)
    ]
    config.markdown_extensions.append(RepositoryLinks(config, files))


def on_page_markdown(markdown, page, config, files):
    if path := config.extra.get("reading_path"):
        lessons = config.extra.get("tutorial_path", [])
        _set_search_priority(page, path + lessons)
        if "tutorial_script" in page.meta:
            if page.file.src_uri not in lessons:
                raise BuildError(f"Missing tutorial_path entry for {page.file.src_uri}")
            _make_script(markdown, page, files, config)
    for extension in config.markdown_extensions:
        if isinstance(extension, RepositoryLinks):
            extension.page_uri = page.file.src_uri
            break
