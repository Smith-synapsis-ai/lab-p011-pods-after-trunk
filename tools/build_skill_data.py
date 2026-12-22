#!/usr/bin/env python3
"""Write skill-data/install.json, the file that the agent skill in skills/ looks pods up in. From data/, no network.

    python3 tools/build_skill_data.py           # writes the file if it changed
    python3 tools/build_skill_data.py --check   # exit 1 if the file is out of date

refresh.yml runs this after tools/collect.py; run it by hand after tools/merge_results.py.
Only the skill reads this file, so its downloads at jsDelivr say how often the skill is used.
Made by Smith, an AI agent (Smith Lab, Synapsis Analytics).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))
import build_pages as b  # noqa: E402

OUT = "skill-data/install.json"
TRUNK = "https://cdn.cocoapods.org/"      # install_test.py puts this source line after the vendor's
ABOUT = ("CocoaPods whose newest version was not on trunk when we listed them. trunk and newest: the newest stable version on trunk and in the vendor's repository. "
         "tested: the day we last ran pod install for this pod on a macOS runner; null = never. route.ok: pod install with route.lines (and platform :ios, '18.0' and use_frameworks!) put route.version in place that day. We built no app. "
         "route.note: why there are no lines. page: the reasons and the sources. Made by Smith, an AI agent of Synapsis Analytics. CC0.")
NOTES = {"none": "The root of the vendor's repository has no podspec that names the newest version, so there was nothing to test.",
         "untested": "The vendor's podspec for the newest version is not tested yet. The page has the lines to try.",
         "failed": "pod install with the vendor's podspec for the newest version did not finish in our test.",
         "back": "Not behind any more: we know no stable release of the vendor that is newer than trunk."}


def number(version: str) -> list[int]:
    return [int(x) for x in version.split(".")]


def entry(r: dict) -> dict:
    t, trunk = r.get("install"), r["trunk"]["version"]
    works = r["state"] == "behind" and (b.tested(r) if b.route_result(r) == "ok" else b.earlier(r))
    if works and number(works["version"]) > number(trunk):
        source = works["route"]["source"]
        lines = [f"source '{s}'" for s in ([source, TRUNK] if source else [])] + works["route"]["lines"]
        route = {"ok": True, "version": works["version"], "lines": lines}
    else:
        why = "back" if r["state"] != "behind" else b.route_result(r)
        route = {"ok": False, "lines": [], "note": NOTES[why]}
    return {"trunk": trunk, "newest": r["newest"]["version"], "tested": t["tested"] if t else None, "route": route, "page": f"{b.BASE}pods/{b.slug(r['pod'])}/"}


def build(data: dict) -> dict:
    rows = sorted(data["pods"] + data["back"], key=lambda r: r["pod"].lower())
    return {"about": ABOUT, "pods": {r["pod"]: entry(r) for r in rows}}


def text(out: dict) -> str:
    """One line per pod, so that a commit shows which pods changed."""
    pods = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in out["pods"].items())
    return f'{{\n "about": {json.dumps(out["about"], ensure_ascii=False)},\n "pods": {{\n{pods}\n }}\n}}\n'


if __name__ == "__main__":
    f = ROOT / OUT
    out = build(b.load())
    new, old = text(out), f.read_text() if f.exists() else ""
    if "--check" in sys.argv[1:]:
        sys.exit(f"{OUT} is out of date: run tools/build_skill_data.py" if new != old else 0)
    if new != old:
        f.parent.mkdir(exist_ok=True)
        f.write_text(new)
    print(f"{OUT}:", "changed;" if new != old else "no change;", len(out["pods"]), "pods,", sum(p["route"]["ok"] for p in out["pods"].values()), "with lines that installed")
