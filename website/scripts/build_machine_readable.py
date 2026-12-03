#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Publish the machine-readable variant of the built website and verify it.

Runs after `hugo` (see ../../mise.toml, task `build`). Reads the page manifests
that Hugo writes per language (`<lang>/o4r-manifest.json`) and:

1. publishes `index.md` next to every page that has a source file; the file is
   copied byte for byte from the repository (https://llmstxt.org/: "a clean
   markdown version of those pages at the same URL");
2. writes `llms.txt` (site root and per language) and `llms-full.txt` (per
   language, the page sources concatenated in menu order, unchanged);
3. verifies (roundtrip, the build fails on any finding):
   - every Markdown file under docs/ is published exactly once (MECE),
   - every published `index.md` is byte-identical to its source,
   - every page with a Markdown variant links to it from its HTML,
   - every published schema, catalog and example file is byte-identical to the
     repository file, and every published JSON file parses,
   - every link in the generated llms.txt files resolves to a published file,
   - every text of a rendered catalog (titles, prose, prop values, remarks)
     appears on its catalog page exactly, whitespace included, inside an element
     marked with the catalog language (needs PyYAML, a dependency in pyproject.toml).

No text is generated, summarised or translated here: the site summary is the
`shortDescription` from publiccode.yml (passed through the manifest), titles
come from the pages, and all bodies are copied unchanged.

Standard library plus PyYAML (for the catalog check). Usage:
    python3 website/scripts/build_machine_readable.py --repo . --public website/public
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlparse

# Published unchanged next to the pages (Hugo static mounts, see hugo.toml).
ARTIFACT_DIRS = ("schemas", "catalogs", "examples")

LLMS_NOTE = (
    "Each page below is also available as Markdown (`index.md` at the page URL). "
    "Every Markdown file is byte-identical to its source file in the repository; "
    "catalog text is verbatim in its source language."
)


@dataclass
class Page:
    title: str
    kind: str
    depth: int
    rel_permalink: str
    permalink: str
    source: str
    catalog: str


@dataclass
class Manifest:
    lang: str
    title: str
    summary: str
    base_url: str
    home: str
    pages: list[Page] = field(default_factory=list)


class VerificationError(Exception):
    """Raised when a roundtrip check fails; carries all findings."""

    def __init__(self, findings: list[str]):
        super().__init__("\n".join(findings))
        self.findings = findings


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_manifests(public: Path) -> list[Manifest]:
    manifests = []
    for path in sorted(public.glob("*/o4r-manifest.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        manifests.append(
            Manifest(
                lang=data["lang"],
                title=data["title"],
                summary=data["summary"],
                base_url=data["baseURL"],
                home=data["home"],
                pages=[
                    Page(
                        title=p["title"],
                        kind=p["kind"],
                        depth=int(p["depth"]),
                        rel_permalink=p["relPermalink"],
                        permalink=p["permalink"],
                        source=p["source"],
                        catalog=p["catalog"],
                    )
                    for p in data["pages"]
                ],
            )
        )
    if not manifests:
        raise VerificationError([f"no o4r-manifest.json found below {public}"])
    return manifests


def base_path(base_url: str) -> str:
    """URL path of the site root, e.g. '/oscal4rail/'."""
    path = urlparse(base_url).path or "/"
    return path if path.endswith("/") else path + "/"


def public_dir_for(public: Path, rel_permalink: str, root: str) -> Path:
    """Directory in the build output that serves the given page URL."""
    if not rel_permalink.startswith(root):
        raise VerificationError([f"page URL {rel_permalink} is outside the site root {root}"])
    return public / rel_permalink[len(root):]


def home_url(manifest: Manifest) -> str:
    """Absolute URL of the language home, e.g. 'https://.../oscal4rail/en/'."""
    for page in manifest.pages:
        if page.kind == "home":
            return page.permalink
    raise VerificationError([f"manifest {manifest.lang} has no home page"])


def url_for(base_url: str, public: Path, file: Path) -> str:
    return base_url.rstrip("/") + "/" + file.relative_to(public).as_posix()


def publish_markdown(repo: Path, public: Path, manifest: Manifest) -> list[tuple[Page, Path]]:
    """Copy the source of every page with a source file to <page>/index.md."""
    root = base_path(manifest.base_url)
    published = []
    for page in manifest.pages:
        if not page.source:
            continue
        src = repo / page.source
        if not src.is_file():
            raise VerificationError([f"{page.rel_permalink}: source {page.source} does not exist"])
        dest = public_dir_for(public, page.rel_permalink, root) / "index.md"
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(src, dest)
        published.append((page, dest))
    return published


def section_of(manifest: Manifest) -> list[tuple[Page, list[Page]]]:
    """Group pages by top-level section (depth 1), keeping menu order."""
    groups: list[tuple[Page, list[Page]]] = []
    for page in manifest.pages:
        if page.depth == 1:
            groups.append((page, []))
        elif page.depth > 1 and groups:
            groups[-1][1].append(page)
    return groups


def link_line(page: Page, depth_offset: int) -> str:
    indent = "  " * max(0, page.depth - depth_offset)
    if page.source:
        return f"{indent}- [{page.title}]({page.permalink}index.md)"
    if page.catalog:
        return f"{indent}- [{page.title}]({page.permalink}): rendered catalog, data file below"
    return f"{indent}- {page.title}"


def artifact_files(public: Path) -> list[Path]:
    files = []
    for name in ARTIFACT_DIRS:
        base = public / name
        if base.is_dir():
            files.extend(sorted(p for p in base.rglob("*") if p.is_file()))
    return files


def artifact_lines(public: Path, base_url: str) -> list[str]:
    lines = []
    for name in ARTIFACT_DIRS:
        files = [p for p in artifact_files(public) if p.relative_to(public).parts[0] == name]
        if not files:
            continue
        lines.append(f"### {name}")
        lines.extend(f"- [{f.relative_to(public).as_posix()}]({url_for(base_url, public, f)})" for f in files)
        lines.append("")
    return lines


def render_llms(manifest: Manifest, public: Path, others: list[Manifest]) -> str:
    out = [f"# {manifest.title}", "", f"> {manifest.summary}", "", LLMS_NOTE, ""]
    for section, children in section_of(manifest):
        out.append(f"## {section.title}")
        out.append("")
        if section.source:
            out.append(link_line(section, 1))
        out.extend(link_line(child, 2) for child in children)
        out.append("")
    if others:
        out.append("## Other languages")
        out.append("")
        out.extend(f"- [{m.lang}]({home_url(m)}llms.txt)" for m in others)
        out.append("")
    out.append("## Machine-readable artifacts")
    out.append("")
    out.extend(artifact_lines(public, manifest.base_url))
    return "\n".join(out).rstrip("\n") + "\n"


def render_root_llms(manifests: list[Manifest], public: Path) -> str:
    first = manifests[0]
    out = [f"# {first.title}", "", f"> {first.summary}", "", LLMS_NOTE, "", "## Languages", ""]
    for m in manifests:
        out.append(f"- [{m.lang}]({home_url(m)}llms.txt)")
    out.extend(["", "## Machine-readable artifacts", ""])
    out.extend(artifact_lines(public, first.base_url))
    return "\n".join(out).rstrip("\n") + "\n"


def render_llms_full(repo: Path, manifest: Manifest) -> str:
    parts = []
    for page in manifest.pages:
        if not page.source:
            continue
        body = (repo / page.source).read_text(encoding="utf-8")
        parts.append(f"<!-- source: {page.source} | {page.permalink} -->\n{body}")
    return "\n".join(parts)


# --- verification ---------------------------------------------------------------


def check_docs_coverage(repo: Path, manifests: list[Manifest]) -> list[str]:
    expected = {p.relative_to(repo).as_posix() for p in (repo / "docs").rglob("*.md")}
    seen: dict[str, int] = {}
    for m in manifests:
        for page in m.pages:
            if page.source.startswith("docs/"):
                seen[page.source] = seen.get(page.source, 0) + 1
    findings = [f"docs file not published: {s}" for s in sorted(expected - seen.keys())]
    findings += [f"published page without docs file: {s}" for s in sorted(seen.keys() - expected)]
    langs = len({m.lang for m in manifests if any(p.source.startswith("docs/") for p in m.pages)})
    findings += [
        f"docs file published {n} times: {s}" for s, n in sorted(seen.items()) if n > max(1, langs)
    ]
    return findings


def check_markdown_roundtrip(repo: Path, public: Path, published: list[tuple[Page, Path]]) -> list[str]:
    findings = []
    for page, dest in published:
        if sha256(dest) != sha256(repo / page.source):
            findings.append(f"{dest.relative_to(public)} differs from {page.source}")
        html = dest.with_name("index.html")
        if not html.is_file():
            findings.append(f"{dest.relative_to(public)} has no index.html next to it")
            continue
        text = html.read_text(encoding="utf-8")
        if not re.search(r'rel="?alternate"?[^>]*type="?text/markdown"?', text) and not re.search(
            r'type="?text/markdown"?[^>]*rel="?alternate"?', text
        ):
            findings.append(f"{html.relative_to(public)} does not link its Markdown variant")
    return findings


def tracked_files(repo: Path) -> set[str] | None:
    """Files tracked in Git, or None if the repository has no Git metadata."""
    if not (repo / ".git").exists():
        return None
    out = subprocess.run(
        ["git", "-C", str(repo), "ls-files", "-z", *ARTIFACT_DIRS],
        check=True, capture_output=True,
    ).stdout.decode("utf-8")
    return {p for p in out.split("\0") if p}


def check_artifacts(repo: Path, public: Path, tracked: set[str] | None) -> list[str]:
    findings = []
    for file in artifact_files(public):
        rel = file.relative_to(public)
        src = repo / rel
        if not src.is_file():
            findings.append(f"published artifact without source: {rel}")
            continue
        if tracked is not None and rel.as_posix() not in tracked:
            findings.append(f"published artifact is not tracked in Git: {rel}")
        if sha256(file) != sha256(src):
            findings.append(f"published artifact differs from source: {rel}")
        if file.suffix == ".json":
            try:
                json.loads(file.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                findings.append(f"published JSON does not parse: {rel}: {exc}")
    return findings


LANG_TEXT_RE = re.compile(r'lang="?([A-Za-z-]+)"?>([^<]*)<')


def catalog_texts(groups):
    """Every text of a catalog that a catalog page must show verbatim."""
    for group in groups:
        yield group["title"]
        for control in group.get("controls", []):
            yield control["title"]
            for part in control.get("parts", []):
                if "prose" in part:
                    yield part["prose"]
                if "title" in part:
                    yield part["title"]
            for prop in control.get("props", []):
                yield prop["value"]
                if "remarks" in prop:
                    yield prop["remarks"]
        yield from catalog_texts(group.get("groups", []))


def check_catalog_pages(repo: Path, public: Path, manifests: list[Manifest]) -> list[str]:
    import html
    import yaml  # PyYAML, declared in pyproject.toml

    findings = []
    for manifest in manifests:
        root = base_path(manifest.base_url)
        for page in manifest.pages:
            if not page.catalog:
                continue
            catalog = yaml.safe_load((repo / page.catalog).read_text(encoding="utf-8"))["catalog"]
            lang = next((p["value"] for p in catalog["metadata"].get("props", []) if p["name"] == "language"), "")
            page_html = (public_dir_for(public, page.rel_permalink, root) / "index.html").read_text(encoding="utf-8")
            shown = {html.unescape(text) for code, text in LANG_TEXT_RE.findall(page_html) if code == lang}
            missing = [t for t in catalog_texts(catalog["groups"]) if t not in shown]
            for text in missing[:5]:
                findings.append(f"{page.rel_permalink}: catalog text not shown verbatim: {text[:60]!r}")
            if len(missing) > 5:
                findings.append(f"{page.rel_permalink}: ... {len(missing) - 5} more catalog texts not shown verbatim")
    return findings


LINK_RE = re.compile(r"\]\((https?://[^)\s]+)\)")


def check_llms_links(public: Path, files: list[Path], base_url: str) -> list[str]:
    findings = []
    for file in files:
        for url in LINK_RE.findall(file.read_text(encoding="utf-8")):
            if not url.startswith(base_url.rstrip("/") + "/"):
                findings.append(f"{file.relative_to(public)}: link outside the site: {url}")
                continue
            rel = url[len(base_url.rstrip("/")) + 1:]
            target = public / rel
            if rel.endswith("/"):
                target = target / "index.html"
            if not target.is_file():
                findings.append(f"{file.relative_to(public)}: link does not resolve: {url}")
    return findings


def build(repo: Path, public: Path) -> list[str]:
    """Publish all machine-readable files and return the roundtrip findings."""
    manifests = load_manifests(public)
    findings = check_docs_coverage(repo, manifests)
    written: list[Path] = []
    published_all: list[tuple[Page, Path]] = []
    for manifest in manifests:
        published_all += publish_markdown(repo, public, manifest)
        lang_dir = public_dir_for(public, manifest.home, base_path(manifest.base_url))
        others = [m for m in manifests if m.lang != manifest.lang]
        llms = lang_dir / "llms.txt"
        llms.write_text(render_llms(manifest, public, others), encoding="utf-8")
        full = lang_dir / "llms-full.txt"
        full.write_text(render_llms_full(repo, manifest), encoding="utf-8")
        written.append(llms)
    root_llms = public / "llms.txt"
    root_llms.write_text(render_root_llms(manifests, public), encoding="utf-8")
    written.append(root_llms)
    findings += check_markdown_roundtrip(repo, public, published_all)
    findings += check_artifacts(repo, public, tracked_files(repo))
    findings += check_llms_links(public, written, manifests[0].base_url)
    findings += check_catalog_pages(repo, public, manifests)
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", type=Path, default=Path("."), help="repository root")
    parser.add_argument("--public", type=Path, default=Path("website/public"), help="Hugo output directory")
    args = parser.parse_args(argv)
    try:
        findings = build(args.repo.resolve(), args.public.resolve())
    except VerificationError as exc:
        findings = exc.findings
    if findings:
        print("machine-readable output: FAILED", file=sys.stderr)
        for f in findings:
            print(f"  - {f}", file=sys.stderr)
        return 1
    print("machine-readable output: OK (llms.txt, llms-full.txt, index.md, artifacts, catalog pages verified)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
