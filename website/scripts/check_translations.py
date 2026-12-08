#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Check translations of documentation files against their English source.

A translation is a page `website/content/**/<name>.<lang>.md` whose front matter
names its source (`o4rtranslationof: docs/...md`) and the SHA-256 of the source file
it was translated from (`o4rsourcesha256`). The English file stays the single
source; this check finds drift, it does not judge the language.

Findings (the build fails on any of them):
- the source file changed since the translation (hash differs): re-verify the
  translation against the source, then update `o4rsourcesha256`;
- the fenced code blocks differ from the source (they are not translated);
- the link targets differ from the source (same multiset; relative links are
  resolved by the site exactly as in the source, see render-link.html);
- the headings differ in number or level, or lack the explicit anchor
  `{#<id>}` equal to the heading id of the English source (anchors stay stable
  across languages).

Standard library only. Usage:
    python3 website/scripts/check_translations.py --repo .
"""

from __future__ import annotations

import argparse
import hashlib
import re
import sys
from pathlib import Path

FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")
HEADING_RE = re.compile(r"^(#{1,6}) +(.+?)\s*$")
EXPLICIT_ID_RE = re.compile(r"\s*\{#([A-Za-z0-9_-]+)\}\s*$")
LINK_RE = re.compile(r"(?<!\!)\[(?:[^\]\\]|\\.)*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")
FRONT_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def front_matter(text: str) -> tuple[dict[str, str], str]:
    m = FRONT_RE.match(text)
    if not m:
        return {}, text
    data: dict[str, str] = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            data[k.strip()] = v.strip().strip('"')
    return data, text[m.end():]


def split_fences(body: str) -> tuple[list[str], list[str]]:
    """Return (fenced blocks as text, remaining prose lines)."""
    blocks: list[str] = []
    prose: list[str] = []
    cur: list[str] | None = None
    marker = ""
    for line in body.splitlines():
        m = FENCE_RE.match(line)
        if cur is None:
            if m:
                cur, marker = [line], m.group(2)[0]
            else:
                prose.append(line)
        else:
            cur.append(line)
            if m and m.group(2)[0] == marker and not m.group(3).strip():
                blocks.append("\n".join(cur))
                cur = None
    if cur is not None:
        blocks.append("\n".join(cur))
    return blocks, prose


def slug(heading: str) -> str:
    """Heading id as Hugo derives it (autoHeadingIDType = github)."""
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading)
    text = re.sub(r"[`*_]", "", text) if False else re.sub(r"[`*]", "", text)
    text = text.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text)
    return text.replace(" ", "-")


def headings(prose: list[str]) -> list[tuple[int, str, str | None]]:
    out = []
    for line in prose:
        m = HEADING_RE.match(line)
        if not m:
            continue
        text = m.group(2)
        e = EXPLICIT_ID_RE.search(text)
        out.append((len(m.group(1)), EXPLICIT_ID_RE.sub("", text), e.group(1) if e else None))
    return out


def links(prose: list[str]) -> list[str]:
    found: list[str] = []
    for line in prose:
        found.extend(LINK_RE.findall(line))
    return sorted(found)


def source_body(text: str) -> str:
    """The source as the content adapter renders it: without the level-1 heading."""
    return re.sub(r"(?m)^# .+?\s*$\n?", "", text, count=1)


def check(repo: Path) -> list[str]:
    findings: list[str] = []
    content = repo / "website" / "content"
    for path in sorted(content.rglob("*.md")):
        rel = path.relative_to(repo)
        text = path.read_text(encoding="utf-8")
        fm, body = front_matter(text)
        src_rel = fm.get("o4rtranslationof")
        if not src_rel:
            continue
        src_path = repo / src_rel
        if not src_path.is_file():
            findings.append(f"{rel}: source {src_rel} does not exist")
            continue
        src_text = src_path.read_text(encoding="utf-8")
        digest = hashlib.sha256(src_text.encode("utf-8")).hexdigest()
        if digest != fm.get("o4rsourcesha256"):
            findings.append(
                f"{rel}: {src_rel} changed since the translation (o4rsourcesha256 is "
                f"{fm.get('o4rsourcesha256', 'missing')}, source is {digest}); "
                "re-verify the translation, then update the hash"
            )
        body = re.sub(r"<!--.*?-->\s*", "", body, count=1, flags=re.S)
        t_blocks, t_prose = split_fences(body)
        s_blocks, s_prose = split_fences(source_body(src_text))
        if t_blocks != s_blocks:
            findings.append(f"{rel}: fenced code blocks differ from {src_rel} (code is not translated)")
        if links(t_prose) != links(s_prose):
            only_t = sorted(set(links(t_prose)) - set(links(s_prose)))
            only_s = sorted(set(links(s_prose)) - set(links(t_prose)))
            findings.append(
                f"{rel}: link targets differ from {src_rel}"
                f" (only in translation: {only_t or '-'}; only in source: {only_s or '-'};"
                f" counts {len(links(t_prose))} vs {len(links(s_prose))})"
            )
        t_heads, s_heads = headings(t_prose), headings(s_prose)
        if [h[0] for h in t_heads] != [h[0] for h in s_heads]:
            findings.append(f"{rel}: headings differ in number or level from {src_rel} ({len(t_heads)} vs {len(s_heads)})")
        else:
            for (lvl, _, tid), (_, stext, _) in zip(t_heads, s_heads):
                if tid != slug(stext):
                    findings.append(f"{rel}: heading for '{stext}' needs the explicit anchor {{#{slug(stext)}}} (has {tid!r})")
    return findings


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default=".", type=Path)
    args = ap.parse_args()
    findings = check(args.repo.resolve())
    if findings:
        print("translation check: FAILED", file=sys.stderr)
        for f in findings:
            print(f"- {f}", file=sys.stderr)
        return 1
    n = sum(1 for p in (args.repo / "website" / "content").rglob("*.md") if "o4rtranslationof" in p.read_text(encoding="utf-8"))
    print(f"translation check: OK ({n} translated page(s) match their source)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
