# SPDX-FileCopyrightText: 2026 DB Systel GmbH
# SPDX-License-Identifier: Apache-2.0
"""Tests for build_machine_readable.py (standard library only).

Run: python3 -m unittest discover -s website/scripts -p "test_*.py"
"""

from __future__ import annotations

import json
import subprocess
import tempfile
import unittest
from pathlib import Path

import build_machine_readable as bmr

BASE = "https://example.org/site/"


def page(title, kind, depth, rel, source="", catalog=""):
    return {
        "title": title,
        "kind": kind,
        "depth": depth,
        "section": "",
        "relPermalink": f"/site/{rel}",
        "permalink": f"{BASE}{rel}",
        "source": source,
        "catalog": catalog,
    }


class Fixture:
    """A minimal repository plus a fake Hugo output for one language."""

    def __init__(self, root: Path, git: bool = True):
        self.repo = root / "repo"
        self.public = root / "public"
        docs = self.repo / "docs"
        (docs / "how-to").mkdir(parents=True)
        (docs / "intro.md").write_text("# Intro\n\nVerbatim text: «Bahn».\n", encoding="utf-8")
        (docs / "how-to" / "x.md").write_text("# How X\n\nStep 1.\n", encoding="utf-8")
        (self.repo / "schemas").mkdir()
        (self.repo / "schemas" / "s.json").write_text('{"a": 1}\n', encoding="utf-8")
        content = self.repo / "website" / "content"
        content.mkdir(parents=True)
        (content / "_index.en.md").write_text("---\ntitle: Home\n---\nHome.\n", encoding="utf-8")
        if git:
            subprocess.run(["git", "init", "-q", str(self.repo)], check=True)
            subprocess.run(["git", "-C", str(self.repo), "add", "."], check=True)

        self.manifest = {
            "lang": "en",
            "title": "Site",
            "summary": "Summary from publiccode.yml.",
            "baseURL": BASE,
            "home": "/site/en/",
            "pages": [
                page("Home", "home", 0, "en/", "website/content/_index.en.md"),
                page("About", "section", 1, "en/about/"),
                page("Intro", "page", 2, "en/about/intro/", "docs/intro.md"),
                page("Guides", "section", 1, "en/guides/"),
                page("How X", "page", 2, "en/guides/x/", "docs/how-to/x.md"),
            ],
        }
        self.write_public()

    def write_public(self):
        en = self.public / "en"
        en.mkdir(parents=True, exist_ok=True)
        (en / "o4r-manifest.json").write_text(json.dumps(self.manifest), encoding="utf-8")
        for p in self.manifest["pages"]:
            d = self.public / p["relPermalink"][len("/site/"):]
            d.mkdir(parents=True, exist_ok=True)
            link = '<link rel="alternate" type="text/markdown" href="index.md">' if p["source"] else ""
            (d / "index.html").write_text(f"<html><head>{link}</head></html>", encoding="utf-8")
        (self.public / "schemas").mkdir(exist_ok=True)
        (self.public / "schemas" / "s.json").write_bytes((self.repo / "schemas" / "s.json").read_bytes())


class BuildMachineReadableTest(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_happy_path_publishes_verbatim_markdown_and_llms(self):
        f = Fixture(self.root)
        self.assertEqual(bmr.build(f.repo, f.public), [])
        published = f.public / "en" / "about" / "intro" / "index.md"
        self.assertEqual(published.read_bytes(), (f.repo / "docs" / "intro.md").read_bytes())
        llms = (f.public / "en" / "llms.txt").read_text(encoding="utf-8")
        self.assertIn("> Summary from publiccode.yml.", llms)
        self.assertIn(f"- [Intro]({BASE}en/about/intro/index.md)", llms)
        self.assertIn(f"- [schemas/s.json]({BASE}schemas/s.json)", llms)
        self.assertTrue((f.public / "llms.txt").is_file())

    def test_llms_full_contains_every_source_once_in_menu_order(self):
        f = Fixture(self.root)
        bmr.build(f.repo, f.public)
        full = (f.public / "en" / "llms-full.txt").read_text(encoding="utf-8")
        self.assertEqual(full.count("<!-- source: docs/intro.md"), 1)
        self.assertEqual(full.count("<!-- source: docs/how-to/x.md"), 1)
        self.assertLess(full.index("docs/intro.md"), full.index("docs/how-to/x.md"))
        self.assertIn("Verbatim text: «Bahn».\n", full)

    def test_unpublished_docs_file_is_reported(self):
        f = Fixture(self.root)
        (f.repo / "docs" / "orphan.md").write_text("# Orphan\n", encoding="utf-8")
        self.assertIn("docs file not published: docs/orphan.md", bmr.build(f.repo, f.public))

    def test_missing_markdown_link_in_html_is_reported(self):
        f = Fixture(self.root)
        (f.public / "en" / "about" / "intro" / "index.html").write_text("<html></html>", encoding="utf-8")
        findings = bmr.build(f.repo, f.public)
        self.assertTrue(any("does not link its Markdown variant" in x for x in findings), findings)

    def test_changed_artifact_is_reported(self):
        f = Fixture(self.root)
        (f.public / "schemas" / "s.json").write_text('{"a": 2}\n', encoding="utf-8")
        self.assertIn("published artifact differs from source: schemas/s.json", bmr.build(f.repo, f.public))

    def test_untracked_artifact_is_reported(self):
        f = Fixture(self.root)
        (f.repo / "schemas" / "local.json").write_text("{}\n", encoding="utf-8")
        (f.public / "schemas" / "local.json").write_text("{}\n", encoding="utf-8")
        self.assertIn("published artifact is not tracked in Git: schemas/local.json", bmr.build(f.repo, f.public))

    def test_invalid_json_artifact_is_reported(self):
        f = Fixture(self.root, git=False)
        (f.repo / "schemas" / "s.json").write_text("{broken", encoding="utf-8")
        (f.public / "schemas" / "s.json").write_text("{broken", encoding="utf-8")
        findings = bmr.build(f.repo, f.public)
        self.assertTrue(any("does not parse" in x for x in findings), findings)

    def test_missing_source_raises(self):
        f = Fixture(self.root)
        f.manifest["pages"][2]["source"] = "docs/missing.md"
        f.write_public()
        with self.assertRaises(bmr.VerificationError):
            bmr.build(f.repo, f.public)

    def _add_catalog_page(self, f, html_text):
        (f.repo / "catalogs").mkdir(exist_ok=True)
        (f.repo / "catalogs" / "c.yaml").write_text(
            "catalog:\n  metadata:\n    props:\n    - name: language\n      value: de\n"
            "  groups:\n  - title: Gruppe\n    controls:\n    - title: Regel\n      parts:\n"
            "      - name: statement\n        prose: |-\n          Zeile eins\n\n          Zeile  zwei\n",
            encoding="utf-8",
        )
        f.manifest["pages"].append(page("C", "page", 2, "en/about/c/", "", "catalogs/c.yaml"))
        f.write_public()
        (f.public / "en" / "about" / "c" / "index.html").write_text(html_text, encoding="utf-8")
        subprocess.run(["git", "-C", str(f.repo), "add", "."], check=True)
        (f.public / "catalogs").mkdir(exist_ok=True)
        (f.public / "catalogs" / "c.yaml").write_bytes((f.repo / "catalogs" / "c.yaml").read_bytes())

    def test_catalog_page_verbatim_passes(self):
        f = Fixture(self.root)
        self._add_catalog_page(f, '<h2 lang="de">Gruppe</h2><h3 lang="de">Regel</h3>'
                                  '<div lang="de">Zeile eins\n\nZeile  zwei</div>')
        self.assertEqual(bmr.build(f.repo, f.public), [])

    def test_catalog_page_collapsed_whitespace_is_reported(self):
        f = Fixture(self.root)
        self._add_catalog_page(f, '<h2 lang="de">Gruppe</h2><h3 lang="de">Regel</h3>'
                                  '<div lang="de">Zeile eins\nZeile zwei</div>')
        findings = bmr.build(f.repo, f.public)
        self.assertTrue(any("not shown verbatim" in x for x in findings), findings)

    def test_main_returns_nonzero_on_findings(self):
        f = Fixture(self.root)
        (f.repo / "docs" / "orphan.md").write_text("# Orphan\n", encoding="utf-8")
        self.assertEqual(bmr.main(["--repo", str(f.repo), "--public", str(f.public)]), 1)


if __name__ == "__main__":
    unittest.main()
