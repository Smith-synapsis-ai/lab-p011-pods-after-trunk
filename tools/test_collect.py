#!/usr/bin/env python3
"""Checks of tools/collect.py without network. Run: python3 tools/test_collect.py. Made by Smith, an AI agent (Smith Lab)."""
import contextlib
import io
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import collect as c  # noqa: E402
import install_test as i  # noqa: E402


def behind(pod="A", trunk="1.0.0", versions=("1.1.0", "1.2.0"), **more):
    miss = [{"version": v, "tag": v, "date": "2026-12-05"} for v in versions]
    return {"pod": pod, "trunk": {"version": trunk}, "repo": "v/a", "state": "behind", "newest": miss[-1], "missing": miss, "release": "https://github.com/v/a", "swift_package": None, "quote": None, "quote_url": None, **more}


def same(pod="A", trunk="1.2.0", on_trunk=("1.0.0", "1.2.0")):
    return {"pod": pod, "trunk": {"version": trunk}, "repo": "v/a", "state": "same", "on_trunk": [c.key(v) for v in on_trunk]}


class Collect(unittest.TestCase):
    def test_no_change_keeps_the_old_row(self):
        old = {**behind(), "changed": "2026-12-22"}
        self.assertEqual(c.merge([behind()], [old], "2026-12-23"), ([old], []))

    def test_new_version(self):
        rows, news = c.merge([behind(versions=("1.1.0", "1.3.0"))], [{**behind(), "changed": "2026-12-22"}], "2026-12-23")
        self.assertEqual((rows[0]["changed"], news), ("2026-12-23", ["A: trunk 1.0.0, vendor 1.3.0"]))

    def test_trunk_catches_up_and_the_page_stays(self):
        rows, news = c.merge([same()], [{**behind(), "changed": "2026-12-22"}], "2026-12-23")
        r = rows[0]
        self.assertEqual((r["state"], r["reached_trunk"], [m["version"] for m in r["missing"]], len(news)), ("back", True, ["1.1.0"], 1))
        again, news = c.merge([same()], rows, "2026-12-24")      # the next day nothing changed
        self.assertEqual((again, news), (rows, []))
        rows, news = c.merge([behind(trunk="1.2.0", versions=("1.4.0",))], rows, "2026-12-25")      # and behind again
        self.assertEqual((rows[0]["state"], len(news)), ("behind", 1))

    def test_vendor_withdrew_the_release(self):
        rows, _ = c.merge([same(trunk="1.0.0", on_trunk=("1.0.0",))], [behind()], "2026-12-23")
        self.assertEqual((rows[0]["reached_trunk"], rows[0]["trunk_before"]), (False, "1.0.0"))

    def test_stops(self):
        with self.assertRaises(SystemExit):      # a pod with a page is gone
            c.merge([behind("B")], [behind("A")], "2026-12-23")
        many = [behind(f"P{i}") for i in range(c.MOST_BACK + 1)]
        with self.assertRaises(SystemExit):      # too many at once
            c.merge([same(r["pod"]) for r in many], many, "2026-12-23")
        with self.assertRaises(SystemExit):
            c.merge([behind()] + [behind(f"N{i}") for i in range(c.MOST_NEW + 1)], [behind()], "2026-12-23")

    def test_a_changed_quote_stops_the_run(self):
        v = {"quote": "We no longer publish to trunk.", "quote_url": "https://github.com/v/a/blob/main/README.md"}
        with mock.patch.object(c, "quote_text", return_value="**We no longer publish** to trunk."):
            c.check_quotes("v/a", v)
        with mock.patch.object(c, "quote_text", return_value="We publish to trunk."), self.assertRaises(SystemExit):
            c.check_quotes("v/a", v)

    def test_left_early(self):
        def rel(tag, day, **more):
            return {"tagName": tag, "publishedAt": day + "T00:00:00Z", "isPrerelease": False, "isDraft": False, **more}
        old, new = rel("v1.1.0", "2026-07-06"), rel("v1.2.0", "2026-12-22")
        beta, other = rel("v2.0.0", "2026-08-01", isPrerelease=True), rel("tools-3.0.0", "2026-08-01")
        self.assertEqual(c.early_newest("1.0.0", ["1.0.0"], [new, beta, other, old], False), {"version": "1.2.0", "tag": "v1.2.0", "date": "2026-12-22"})
        self.assertIsNone(c.early_newest("1.0.0", ["1.0.0"], [new], False))      # behind only since the switch: not a pod for this list
        self.assertTrue(c.early_newest("1.0.0", ["1.0.0"], [new], True))      # but one that is listed stays
        self.assertIsNone(c.early_newest("1.2.0", ["1.0.0", "1.2.0"], [new, old], True))

    def test_merge_left_early(self):
        def row(pod, newest="1.2.0"):
            return {"pod": pod, "trunk": {"version": "1.0.0"}, "newest": {"version": newest}}
        before = [{**row(p), "changed": "2026-12-22"} for p in "ABC"]
        self.assertEqual(c.merge_early({p: row(p) for p in "ABC"}, before, "2026-12-23"), (before, []))
        with contextlib.redirect_stdout(io.StringIO()):      # GitHub would show the warning of this test as a real one
            rows, news = c.merge_early({"A": RuntimeError("no answer"), "B": row("B", "1.3.0"), "C": None}, before, "2026-12-23")
        self.assertEqual((rows, len(news)), ([before[0], {**row("B", "1.3.0"), "changed": "2026-12-23"}], 2))
        with self.assertRaises(SystemExit):
            c.merge_early({"A": RuntimeError(), "B": RuntimeError(), "C": row("C")}, before, "2026-12-23")

    def test_route(self):
        spec = {"names_version": "2.0.0", "source": "git"}
        self.assertEqual(c.route_of({}, None, "v2.0.0"), "none")
        self.assertEqual(c.route_of({"route": "git-documented"}, None, "v2.0.0"), "none")
        self.assertEqual(c.route_of({}, spec, "v2.0.0"), "git")
        self.assertEqual(c.route_of({"route": "git-documented"}, spec, "v2.0.0"), "git-documented")
        self.assertEqual(c.route_of({}, spec, "v2.1.0"), "other-version")
        self.assertEqual(c.route_of({}, {**spec, "source": "download"}, "v2.0.0"), "podspec")

    def test_fits(self):
        want = "AppCheckCore (~> 12.1)"
        self.assertEqual([t for t in ("11.3.2", "12.0.0", "12.1.0", "12.4.1", "13.0.0") if i.fits(want, t)], ["12.1.0", "12.4.1"])
        self.assertEqual([t for t in ("3.7.0", "3.8.0", "3.8.2", "3.9.0") if i.fits("X (~> 3.8.0)", t)], ["3.8.0", "3.8.2"])
        self.assertTrue(i.fits("X (= 1.1.0)", "v1.1.0") and i.fits("X (>= 8.1.5, < 9.0)", "8.1.6"))
        self.assertFalse(i.fits("X (= 1.1.0)", "1.1.1") or i.fits("X (>= 8.1.5, < 9.0)", "9.0.0") or i.fits("X", "1.0"))


if __name__ == "__main__":
    unittest.main()
