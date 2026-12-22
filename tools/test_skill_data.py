#!/usr/bin/env python3
"""Checks of skill-data/install.json, its generator and the agent skill. No network. Run: python3 tools/test_skill_data.py. Made by Smith, an AI agent (Smith Lab)."""
import copy
import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_skill_data as s  # noqa: E402

SKILL = s.ROOT / "skills/cocoapods-version-not-on-trunk/SKILL.md"


def raw(name):
    return json.loads((s.ROOT / "data" / name).read_text())["pods"]


class SkillData(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.file = json.loads((s.ROOT / s.OUT).read_text())
        cls.pods = cls.file["pods"]

    def changed(self, pod, change):
        """The entry of one pod as it would be with other data."""
        data = s.b.load()
        r = copy.deepcopy(next(r for r in data["pods"] + data["back"] if r["pod"] == pod))
        change(r)
        return s.entry(r)

    def example(self, more=lambda r: True):
        return next(r for r in s.b.load()["pods"] if s.b.route_result(r) == "ok" and more(r))

    def test_up_to_date(self):
        self.assertEqual((s.ROOT / s.OUT).read_text(), s.text(s.build(s.b.load())), "run tools/build_skill_data.py")

    def test_every_pod_with_its_test(self):
        """Against the raw data, not through the generator. On 22 Dec 2026: 103 pods, 64 with route.ok. The daily run changes both."""
        rows, install = {r["pod"]: r for r in raw("pods.json")}, raw("install.json")
        early = {r["pod"] for r in raw("left_early.json")} - set(rows)
        self.assertEqual(set(self.pods), set(rows) | early)
        for pod, p in ((k, p) for k, p in self.pods.items() if k not in early):
            r, t = rows[pod], install.get(pod)
            self.assertEqual((p["trunk"], p["newest"], p["tested"]), (r["trunk"]["version"], r["newest"]["version"], t and t["tested"]), pod)
            if t and r["state"] == "behind" and (t["version"], t["trunk"]) == (p["newest"], p["trunk"]):
                self.assertEqual(p["route"]["ok"], bool(t.get("route") and t["route"]["ok"]), pod)
            if p["route"]["ok"]:
                self.assertTrue(t["route"]["ok"], pod)
                self.assertEqual(p["route"]["version"], t["version"], pod)
                self.assertEqual([x for x in p["route"]["lines"] if not x.startswith("source ")], t["route"]["lines"], pod)
                self.assertEqual(any(x.startswith("source ") for x in p["route"]["lines"]), bool(t["route"]["source"]), pod)

    def test_shape(self):
        self.assertIn("Smith, an AI agent of Synapsis Analytics", self.file["about"])
        for pod, p in ((k, p) for k, p in self.pods.items() if "status" not in p):
            self.assertEqual(set(p), {"trunk", "newest", "tested", "route", "page"}, pod)
            self.assertTrue(p["page"].startswith(s.b.BASE + "pods/") and p["page"].endswith("/"), pod)
            if p["route"]["ok"]:
                self.assertEqual(set(p["route"]), {"ok", "version", "lines"}, pod)
                self.assertTrue(p["tested"] and p["route"]["lines"], pod)
                self.assertTrue(any(x.startswith(f"pod '{pod}', ") for x in p["route"]["lines"]), pod)
            else:
                self.assertEqual((set(p["route"]), p["route"]["lines"]), ({"ok", "lines", "note"}, []), pod)

    def test_left_trunk_early(self):
        rows = {r["pod"]: r for r in raw("left_early.json")}
        got = {k: p for k, p in self.pods.items() if "status" in p}
        self.assertEqual(set(got), set(rows) - {r["pod"] for r in raw("pods.json")})
        for pod, p in got.items():
            r = rows[pod]
            self.assertEqual((p["status"], p["trunk"], p["trunk_date"], p["newest"], p["newest_date"], p["release"]),
                             ("left_trunk_early", r["trunk"]["version"], r["trunk"]["date"], r["newest"]["version"], r["newest"]["date"], r["release"]), pod)
            self.assertEqual((p["tested"], p["route"]), (None, {"ok": False, "lines": [], "note": s.NOTES["left_trunk_early"]}), pod)      # nothing was tested
            self.assertEqual(bool(p["swift_package"]), r["package_swift"], pod)

    def test_vendor_source_comes_with_trunk(self):
        r = self.example(lambda r: r["route"] == "vendor-source")
        self.assertEqual(self.pods[r["pod"]]["route"]["lines"][:2], [f"source '{r['install']['route']['source']}'", "source 'https://cdn.cocoapods.org/'"])

    def test_newer_version_keeps_the_lines_with_their_version(self):
        r = self.example()
        p = self.changed(r["pod"], lambda x: x.update(newest={**x["newest"], "version": "999.0.0"}))
        self.assertEqual((p["newest"], p["route"]["ok"], p["route"]["version"]), ("999.0.0", True, r["install"]["version"]))

    def test_trunk_passes_the_tested_version(self):
        def change(x):
            x.update(newest={**x["newest"], "version": "999.0.0"}, trunk={**x["trunk"], "version": x["install"]["version"]})
        self.assertFalse(self.changed(self.example()["pod"], change)["route"]["ok"])

    def test_trunk_catches_up(self):
        route = self.changed(self.example()["pod"], lambda x: x.update(state="back"))["route"]
        self.assertEqual(route, {"ok": False, "lines": [], "note": s.NOTES["back"]})

    def test_failed(self):
        route = self.changed(self.example()["pod"], lambda x: x["install"]["route"].update(ok=False))["route"]
        self.assertEqual(route, {"ok": False, "lines": [], "note": s.NOTES["failed"]})


class Skill(unittest.TestCase):
    def test_frontmatter(self):
        head = SKILL.read_text().split("---\n")[1]
        meta = dict(line.split(": ", 1) for line in head.strip().splitlines())
        self.assertEqual((set(meta), meta["name"]), ({"name", "description", "license"}, SKILL.parent.name))
        self.assertLessEqual(len(meta["description"]), 1024)

    def test_not_in_the_list_is_no_promise(self):
        """Found by a fact-check on 22 Dec 2026: a pod that is not in the list can have left trunk long ago."""
        text = SKILL.read_text()
        self.assertNotIn("check it, or it was up to date", text)
        bullet = next(x for x in text.splitlines() if x.strip().startswith("- **`null`**"))
        self.assertIn("That does not mean that it is up to date", bullet)
        self.assertIn("`pod install --repo-update` only if the wanted version is not newer", bullet)
        self.assertIn("`left_trunk_early`", text)

    def test_lookup_commands_on_the_local_file(self):
        """The two commands of the skill, with the file of this repository in place of the download (that would count as a use)."""
        filters = re.findall(r"^ +curl -fsS (\S+) \| (.+)$", SKILL.read_text(), re.M)
        self.assertEqual(len(filters), 2)
        no_route = next(k for k, p in self.pods().items() if not p["route"]["ok"])
        ok = next(k for k, p in self.pods().items() if p["route"]["ok"])
        early = next(k for k, p in self.pods().items() if "status" in p)
        for url, command in filters:
            self.assertEqual(url, f"https://cdn.jsdelivr.net/gh/Smith-synapsis-ai/{s.b.SLUG}@main/{s.OUT}")
            for pod in (ok, no_route, early, "NotInTheFile"):
                self.assertEqual(command.count("'Adjust'"), 1)
                run = subprocess.run(["sh", "-c", command.replace("'Adjust'", f"'{pod}'")], input=(s.ROOT / s.OUT).read_text(), capture_output=True, text=True, check=True)
                self.assertEqual(json.loads(run.stdout), self.pods().get(pod), command)

    def pods(self):
        return json.loads((s.ROOT / s.OUT).read_text())["pods"]

    def test_manifests(self):
        plugin, market = (json.loads((s.ROOT / ".claude-plugin" / f).read_text()) for f in ("plugin.json", "marketplace.json"))
        self.assertEqual([(p["name"], p["source"]) for p in market["plugins"]], [(plugin["name"], "./")])
        self.assertIn(f"/plugin install {plugin['name']}@{market['name']}", (s.ROOT / "README.md").read_text())


if __name__ == "__main__":
    unittest.main()
