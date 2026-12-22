#!/usr/bin/env python3
"""Write the table of pods into README.md, between the two marks, from data/. No network.

    python3 tools/readme_table.py           # writes README.md if the table changed
    python3 tools/readme_table.py --check   # exit 1 if README.md is out of date

refresh.yml runs this after tools/collect.py; run it by hand after tools/merge_results.py.
Made by Smith, an AI agent (Smith Lab, Synapsis Analytics).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "site"))
import build_pages as b  # noqa: E402

START, END = "<!-- table:start (tools/readme_table.py writes this part) -->", "<!-- table:end -->"
COCOAPODS = {"git": "git tag", "podspec": "podspec at the git tag", "git-documented": "git tag", "vendor-source": "vendor's spec repo"}


def where(r: dict) -> str:
    """The places the page of this pod shows. A route that failed in the test is not one of them."""
    ways = ["Swift package"] if r["swift_package"] else []
    if b.route_result(r) in ("ok", "untested"):
        ways.append(COCOAPODS[r["route"]])
    return ", ".join(ways) or "see the page"


def tested(r: dict) -> str:
    result, t, e = b.route_result(r), b.tested(r), b.earlier(r)
    if result == "ok":
        return f"installs ({b.day(t['tested'])})"
    if result == "failed":
        return f"did not install ({b.day(t['tested'])})"
    if result == "none":
        return "podspec names another version" if r["route"] == "other-version" else "no podspec to test"
    return f"not yet; {e['version']} installed ({b.day(e['tested'])})" if e and e["version"] != r["newest"]["version"] else "not yet"


def table(data: dict) -> str:
    rows, n = data["pods"], len(data["pods"])
    count = [sum(b.route_result(r) == k for r in rows) for k in ("ok", "failed", "untested", "none")]
    waiting = f"{count[2]} {'is' if count[2] == 1 else 'are'} not tested yet. " if count[2] else ""
    out = [f"{n} pods as of {b.day(data['collected'])}, from {len({r['repo'] for r in rows})} vendor repositories. We ran `pod install` for the way through CocoaPods: "
           f"it put the new version in place for {count[0]} pods{f' and failed for {count[1]}' if count[1] else ''}. {waiting}{count[3]} have no podspec that names the new version in the root of the vendor's repository. We did not build an app.", "",
           "| Pod (link: why, and the lines for your Podfile) | On trunk | Vendor has | Where the new version is | `pod install` test |", "|---|---|---|---|---|"]
    out += [f"| [{r['pod']}]({b.BASE}pods/{b.slug(r['pod'])}/) | {r['trunk']['version']} | {r['newest']['version']} | {where(r)} | {tested(r)} |" for r in rows]
    if data["back"]:
        out += ["", "No longer behind: " + ", ".join(f"[{r['pod']}]({b.BASE}pods/{b.slug(r['pod'])}/) (trunk has {r['trunk']['version']})" for r in data["back"]) + "."]
    if data["early"]:
        out += ["", f"**Behind since before the switch.** For these {len(data['early'])} pods the vendor released a newer stable version before 2 December 2026 that is not on trunk. We tested no way to install it, so they have no page. The link goes to the vendor's release: "
                + ", ".join(f"[{r['pod']}]({r['release']}) (trunk {r['trunk']['version']}, vendor {r['newest']['version']})" for r in data["early"]) + "."]
    return "\n".join(out)


def readme(text: str, data: dict) -> str:
    head, rest = text.split(START)
    return f"{head}{START}\n{table(data)}\n{END}{rest.split(END)[1]}"


if __name__ == "__main__":
    f = ROOT / "README.md"
    old = f.read_text()
    new = readme(old, b.load())
    if "--check" in sys.argv[1:]:
        sys.exit("README.md is out of date: run tools/readme_table.py" if new != old else 0)
    if new != old:
        f.write_text(new)
    print("README.md:", "changed" if new != old else "no change")
