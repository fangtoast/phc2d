"""Present repository sources and local evidence in the standalone MkDocs site."""

from __future__ import annotations

import posixpath
import subprocess
from pathlib import Path
from urllib.parse import quote, unquote, urlsplit, urlunsplit
from xml.etree import ElementTree

from markdown.extensions import Extension
from markdown.treeprocessors import Treeprocessor
from mkdocs.structure.files import File, Files, InclusionLevel


_LOCAL_EVIDENCE = {"runs", "data", "checkpoints", ".agent", ".codex_tmp"}
_SOURCE_TYPES = {".md", ".py", ".sh", ".toml", ".yaml", ".yml", ".json", ".txt"}
_SOURCE_ROOTS = {"experiments", "configs", "src", "scripts", "jobs", "tests"}
_SOURCE_CATALOGS = {"data/catalog.yaml", "data/README.md", "runs/README.md"}
_MAX_SOURCE_BYTES = 1024 * 1024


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
    for extension in config.markdown_extensions:
        if isinstance(extension, RepositoryLinks):
            extension.page_uri = page.file.src_uri
            break
