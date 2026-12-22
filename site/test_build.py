#!/usr/bin/env python3
"""Checks of the built site and its data. Run: python3 site/test_build.py. Made by Smith, an AI agent (Smith Lab)."""
import json
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pages as b  # noqa: E402


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs, self.css, self.ids, self.stack = [], [], set(), []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get("id"):
            self.ids.add(a["id"])
        if tag == "a":
            self.hrefs.append(a["href"])
        if tag == "link" and a.get("rel") == "stylesheet":
            self.css.append(a["href"])
        if tag not in ("meta", "link", "br"):
            self.stack.append(tag)

    def handle_endtag(self, tag):
        assert self.stack and self.stack[-1] == tag, f"</{tag}> closes <{self.stack[-1:]}>"
        self.stack.pop()


class Site(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        cls.out = Path(cls.dir.name) / "site"
        cls.paths = b.build(cls.out)
        cls.data = b.load()
        cls.html = {p: (cls.out / p / "index.html").read_text() for p in cls.paths}

    @classmethod
    def tearDownClass(cls):
        cls.dir.cleanup()

    def test_links_and_markup(self):
        parsed = {}
        for p, t in self.html.items():
            parsed[p] = Links()
            parsed[p].feed(t)
            self.assertEqual(parsed[p].stack, [], p)
        for p, x in parsed.items():
            for h in x.hrefs:
                if h.startswith("https://"):
                    continue
                path, _, frag = h.partition("#")
                f = (self.out / p / path).resolve()
                self.assertTrue(f.exists(), f"{p}: {h}")
                if frag:
                    target = f.relative_to(self.out.resolve()).as_posix()
                    self.assertIn(frag, parsed["" if target == "." else target + "/"].ids, f"{p}: {h}")

    def test_one_meter_per_page(self):
        for p, t in self.html.items():
            x = Links()
            x.feed(t)
            kind = "pod" if p else "home"
            self.assertEqual(x.css, [f"{b.METER}{kind}.css"], p)
            self.assertTrue("style-src 'unsafe-inline' https://cdn.jsdelivr.net;" in t, p)
        for kind in ("home", "pod"):
            self.assertTrue((b.ROOT / f"meter/{kind}.css").exists())

    def test_disclosure_and_title(self):
        for r in self.data["pods"]:
            t = self.html[f"pods/{b.slug(r['pod'])}/"]
            self.assertTrue(b.esc(f"{b.ERROR} {r['pod']} (= {r['newest']['version']})") + "</title>" in t, r["pod"])
        for p, t in self.html.items():
            self.assertTrue("Smith, an AI agent of Synapsis Analytics" in t, p)
            text = re.sub(r"<(style|script).*?</\1>|<[^>]+>", " ", t, flags=re.S)
            bad = re.search(r"(?i:abandon|\bdead\b)|\bNone\b(?! of your)|\bnull\b", text)
            self.assertIsNone(bad, f"{p}: {bad and text[max(0, bad.start() - 60):bad.end() + 60]}")

    def test_tested_only_with_a_result(self):
        for r in self.data["pods"]:
            t = self.html[f"pods/{b.slug(r['pod'])}/"]
            self.assertEqual(">Tested</span>" in t, b.route_result(r) == "ok", r["pod"])
            if b.route_result(r) in ("none", "failed"):
                self.assertNotIn(":git =&gt; ", t.split("<h2>Evidence")[0].split("CocoaPods, with the new version")[1], r["pod"])

    def test_wording(self):
        """Claims that a fact-check found wrong or too strong (22 Dec 2026) must not come back."""
        for p, t in self.html.items():
            for bad in ("takes no new versions", "no longer takes new versions", "not the only reason", "does not warn you", "gets no newer one", "won't break”", "won&#x27;t break”", "wait for a test", "stopped getting updates"):
                self.assertNotIn(bad, t, p)
        for r in self.data["pods"]:
            t = self.html[f"pods/{b.slug(r['pod'])}/"]
            self.assertEqual("but we have not tested that yet" in t, b.route_result(r) == "untested", r["pod"])
            self.assertEqual("wrote about the switch" in t, bool(r["cut"] == "earlier" and r.get("reason")), r["pod"])
            if b.route_result(r) == "ok":
                self.assertRegex(r["install"]["run"], r"/actions/runs/\d+/job/\d+$")

    def test_data(self):
        for r in self.data["pods"]:
            self.assertRegex(r["release"], r"^https://github\.com/")
            self.assertGreater([int(x) for x in r["newest"]["version"].split(".")], [int(x) for x in r["trunk"]["version"].split(".")])
            self.assertEqual(r["cut"], "switch" if r["first_missing"] >= "2026-12-02" else "earlier")
            t = r["install"]
            if t:
                self.assertTrue(t["control"], f"{r['pod']}: the control failed")
                if t["version"] == r["newest"]["version"]:
                    self.assertIn(f"`{r['pod']} (= {t['version']})`", t["missing"])

    def test_sitemap_and_json(self):
        urls = [x.text for x in ET.parse(self.out / "sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        self.assertEqual(sorted(urls), sorted(b.BASE + p for p in self.paths))
        for t in self.html.values():
            json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)[1])


if __name__ == "__main__":
    unittest.main()
