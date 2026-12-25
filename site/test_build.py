#!/usr/bin/env python3
"""Checks of the built site and its data. Run: python3 site/test_build.py. Made by Smith, an AI agent (Smith Lab)."""
import json
import re
import shutil
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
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
            for bad in ("takes no new versions", "no longer takes new versions", "not the only reason", "does not warn you", "gets no newer one", "won't break”", "won&#x27;t break”", "wait for a test", "stopped getting updates",
                        # found by the second fact-check of 22 Dec 2026
                        "that we could not find", "The first release that is not on trunk", "First version not on trunk", "The error is the same for each of them", "0 are not tested",
                        # found by the third fact-check of 22 Dec 2026: "not here" is no promise that a pod is up to date
                        "check it, or it was up to date", "1 are not tested"):
                self.assertNotIn(bad, t, p)
        self.assertNotIn("check it, or it was up to date", (b.ROOT / "README.md").read_text())
        self.assertIn('does not mean "up to date"', self.html[""])
        self.assertIn('does not mean "up to date"', (b.ROOT / "README.md").read_text())
        for r in self.data["pods"]:
            t = self.html[f"pods/{b.slug(r['pod'])}/"]
            self.assertEqual("but we have not tested that yet" in t, b.route_result(r) == "untested", r["pod"])
            self.assertEqual("wrote about the switch" in t, bool(r["cut"] == "earlier" and r.get("reason")), r["pod"])
            if b.route_result(r) == "ok":
                self.assertRegex(r["install"]["run"], r"/actions/runs/\d+/job/\d+$")

    def test_evidence_of_a_test(self):
        """A test result links its log, and says where the exact lines are."""
        for r in self.data["pods"]:
            t, x = self.html[f"pods/{b.slug(r['pod'])}/"], b.tested(r)
            if b.route_result(r) in ("ok", "failed"):
                self.assertIn(f'href="{x["run"]}"', t, r["pod"])
            if b.route_result(r) == "ok":
                self.assertEqual("The log shows these lines" in t, bool(x["route"].get("log_lines")), r["pod"])
                self.assertTrue("The log shows these lines" in t or "blob/main/data/install.json" in t, r["pod"])
            self.assertEqual("We tested the newest one" in t or "We tested this one" in t, bool(x), r["pod"])

    def test_firebase(self):
        for r in self.data["pods"]:
            t = self.html[f"pods/{b.slug(r['pod'])}/"]
            google = r["repo"] == "firebase/firebase-ios-sdk"
            shows_lines = b.route_result(r) in ("ok", "untested")
            self.assertEqual("We will not provide official support for installing Firebase directly from the podspec" in t, google and shows_lines, r["pod"])
            self.assertEqual("did not give this pod a new version" in t, bool(r["unchanged"]), r["pod"])
        if any(r["pod"] == "Firebase" for r in self.data["pods"]):
            self.assertIn("not subspecs such as Firebase/Auth", self.html["pods/firebase/"])

    def test_stream(self):
        """Stream left CocoaPods with version 5. What it wrote about version 4 is not the reason."""
        for r in (r for r in self.data["pods"] if r["repo"] == "GetStream/stream-chat-swift"):
            t = self.html[f"pods/{b.slug(r['pod'])}/"]
            self.assertIn("<blockquote><p>Legacy CocoaPods support and podspecs were removed.</p></blockquote>", t)
            self.assertIn("4.104.0 is not on trunk either", t)

    def test_left_early(self):
        early, t = self.data["early"], self.html[""]
        self.assertGreater(len(early), 0)
        self.assertFalse({r["pod"] for r in early} & {r["pod"] for r in self.data["pods"] + self.data["back"]})
        section = t.split('<h2 id="early">')[1].split("<h2")[0]
        self.assertEqual(section.count('<th scope="row">'), len(early))
        self.assertIn(f"For these {len(early)} pods", section)
        for r in early:
            self.assertIn(f'<th scope="row">{b.esc(r["pod"])}</th>', section)
            self.assertIn(f'<a href="{r["release"]}">{r["newest"]["version"]}</a>', section)
            self.assertGreater([int(x) for x in r["newest"]["version"].split(".")], [int(x) for x in r["trunk"]["version"].split(".")])
        self.assertNotRegex(section, r":git|:podspec|pod &#x27;")      # no Podfile lines: nothing was tested
        self.assertNotIn("early", json.loads((self.out / "data/pods.json").read_text()))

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

    def test_readme_table(self):
        import readme_table
        text = (b.ROOT / "README.md").read_text()
        self.assertEqual(text, readme_table.readme(text, self.data), "run tools/readme_table.py")
        self.assertIn("Smith, an AI agent of [Synapsis Analytics]", text)
        self.assertNotRegex(text, r"\b0 (are|is) not tested|failed for 0")

    def variant(self, change, checked_at=""):
        """The site as it would be with other data: change gets pods.json and install.json."""
        root = Path(self.dir.name) / self.id()
        shutil.copytree(b.ROOT / "data", root / "data")
        files = [root / "data/pods.json", root / "data/install.json"]
        data = [json.loads(f.read_text()) for f in files]
        change(*data)
        for f, d in zip(files, data):
            f.write_text(json.dumps(d))
        paths = b.build(root / "site", root, checked_at)
        return {p: (root / "site" / p / "index.html").read_text() for p in paths}, b.load(root)

    def test_trunk_catches_up(self):
        def change(pods, install):
            for r, reached, trunk in zip([r for r in pods["pods"] if r["state"] == "behind"][:3], (True, False, False), (None, "999.0.0", "")):
                before = r["trunk"]["version"]
                trunk = r["newest"]["version"] if trunk is None else trunk or before
                r.update(state="back", since="2026-12-24", reached_trunk=reached, trunk_before=before, trunk={**r["trunk"], "version": trunk}, missing=[] if reached else r["missing"])
        html, data = self.variant(change)
        self.assertEqual(sorted(html), sorted(self.html))      # every address stays
        r = data["back"][0]
        t = html[f"pods/{b.slug(r['pod'])}/"]
        self.assertIn(f"<title>{b.esc(r['pod'])} {r['newest']['version']} is on CocoaPods trunk now</title>", t)
        for t in [html[""]] + [html[f"pods/{b.slug(r['pod'])}/"] for r in data["back"]]:
            self.assertNotRegex(re.sub(r"<(style|script).*?</\1>|<[^>]+>", " ", t, flags=re.S), r"\bNone\b(?! of your)")
        self.assertIn("No longer behind", html[""])
        self.assertIn(f"We found {len(self.data['pods']) - 3} well-known pods", html[""])

    def test_new_version_and_new_pod(self):
        pod = next(r["pod"] for r in self.data["pods"] if b.route_result(r) == "ok" and len(r["install"]["route"]["lines"]) > 1)

        def change(pods, install):
            r = next(r for r in pods["pods"] if r["pod"] == pod)
            new = {"version": "999.0.0", "tag": "999.0.0", "date": "2026-12-24"}
            r.update(newest=new, missing=r["missing"] + [new])
            pods["pods"].append({**r, "pod": "BrandNew", "quote": None, "reason": None, "looked": None, "cut": "switch", "first_missing": "2026-12-24", "missing": [new]})
        # A "checked" time one hour after the data's own collection. A fixed day here passed only until that day came (25 Dec 2026).
        later = (datetime.strptime(self.data["collected"], "%Y-%m-%dT%H:%M:%SZ") + timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M:%SZ")
        html, data = self.variant(change, later)
        t = html[f"pods/{b.slug(pod)}/"]
        old = next(r for r in self.data["pods"] if r["pod"] == pod)
        self.assertIn(f"{b.ERROR} {pod} (= 999.0.0)</title>", t)
        self.assertNotIn(">Tested</span>", t)
        self.assertIn(">Not tested yet</span>", t)
        self.assertIn(b.pre("\n".join(old["install"]["route"]["lines"])), t)      # the lines that worked before
        t = html["pods/brandnew/"]
        self.assertIn(">Not tested yet</span>", t)
        self.assertIn("We have not looked for a statement of this vendor yet", t)
        self.assertTrue(all(b.moment(later) in x for x in html.values()))

    def test_sitemap_and_json(self):
        urls = [x.text for x in ET.parse(self.out / "sitemap.xml").iter("{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
        self.assertEqual(sorted(urls), sorted(b.BASE + p for p in self.paths))
        for t in self.html.values():
            json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)[1])


if __name__ == "__main__":
    unittest.main()
