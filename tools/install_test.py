#!/usr/bin/env python3
"""Ask CocoaPods itself, on a macOS runner, for every pod in data/pods.json:

  control   pod 'X', '<newest version on trunk>'   must resolve
  missing   pod 'X', '<newest upstream version>'   what does pod install say?
  route     the lines that install the new version from the vendor's repository or spec repo, if there is such a way:
            pod install must finish, Podfile.lock must name the new version, and the pod's folder must have files.
            When pod install asks for another pod that trunk does not have, the same kind of line is added for that
            pod (if the vendor has a podspec with that version), and pod install runs again.

    python3 tools/install_test.py --shard 0/5 --out results-0.json
    python3 tools/install_test.py --only untested --size 5 --plan     # prints the shards as JSON, runs nothing

This runs podspecs, which are Ruby code from the vendors: run it only in a throwaway machine such as a CI runner.
It proves that the pod installs. It does not build an app.
Made by Smith, an AI agent (Smith Lab, Synapsis Analytics).
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect import ROOT, bare, get, key, ls_tags, podspec_at, trunk  # noqa: E402

ROUTES = ("git", "podspec", "git-documented", "vendor-source")
TRUNK = "https://cdn.cocoapods.org/"
WANTS = re.compile(r"None of your spec sources contain a spec satisfying the dependenc(?:y|ies): `([^`]+)`")
ABSENT = re.compile(r"Unable to find a specification for `([^`]+)`")


def podfile(lines, source=None) -> str:
    return "\n".join([*(f"source '{s}'" for s in [source, TRUNK] if s), "install! 'cocoapods', :integrate_targets => false", "platform :ios, '18.0'",
                      "use_frameworks!", "target 'Demo' do", *(f"  {x}" for x in lines), "end", ""])


def pod_install(text: str, work: Path, stop_at_download=False, limit=900):
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    (work / "Podfile").write_text(text)
    p = subprocess.Popen(["pod", "install", "--no-ansi", "--no-repo-update"], cwd=work, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    out, end = [], time.time() + limit
    for line in p.stdout:
        out.append(line)
        if stop_at_download and line.startswith("Installing "):
            p.kill()
            break
        if time.time() > end:
            p.kill()
            out.append("TIMEOUT\n")
            break
    code = p.wait()
    return code, "".join(out)


def spec_line(repo, tag, spec, pod) -> str:
    if spec["source"] == "git":
        return f"pod '{pod}', :git => 'https://github.com/{repo}.git', :tag => '{tag}'"
    return f"pod '{pod}', :podspec => 'https://raw.githubusercontent.com/{repo}/{tag}/{spec['file']}'"


def helper(name, want, r, rows):
    """A line for a pod that the new version needs and trunk does not have."""
    root = name.split("/")[0]
    spec = podspec_at(r["repo"], r["newest"]["tag"], root)
    if spec:
        return spec_line(r["repo"], r["newest"]["tag"], spec, root)
    o = rows.get(root)
    if o and o["route"] in ("git", "podspec", "git-documented") and (not want or o["newest"]["version"] in want):
        return spec_line(o["repo"], o["newest"]["tag"], o["podspec"], root)
    repo = json.loads((ROOT / "data/watch.json").read_text())["dependencies"].get(root)
    if repo:      # its own vendor repository: the newest tag that fits and has a podspec with that version
        for tag in sorted((t for t in ls_tags(repo) if key(t) and fits(want, t)), key=key, reverse=True)[:3]:
            spec = podspec_at(repo, tag, root)
            if spec and spec["names_version"] == bare(tag):
                return spec_line(repo, tag, spec, root)
    return from_trunk_source(root, want)


def from_trunk_source(root: str, want: str) -> str | None:
    """The repository that trunk's newest podspec of this pod downloads from, if it has a tag of the same form for a version that fits."""
    try:
        t = trunk(root)
    except (IndexError, KeyError, ValueError):      # not on trunk at all
        return None
    source = json.loads(get(t["podspec"]))["source"]
    repo = re.search(r"github\.com[:/]+([^/]+/[^/]+?)(?:\.git)?/?$", source.get("git") or "")
    tag = source.get("tag") or ""
    if not repo or not tag.endswith(t["version"]):
        return None
    prefix = tag.removesuffix(t["version"])      # for example core- in core-1.0.9
    versions = [x.removeprefix(prefix) for x in ls_tags(repo[1]) if x.startswith(prefix)]
    for v in sorted((v for v in versions if key(v) and fits(want, v)), key=key, reverse=True)[:3]:
        spec = podspec_at(repo[1], prefix + v, root)
        if spec and spec["source"] == "git" and spec["names_version"] in (v, None):
            return spec_line(repo[1], prefix + v, spec, root)
    return None


def fits(want: str, tag: str) -> bool:
    """Is this version right for `Name (~> 12.1)`? Knows ~>, = and >=; anything else: no."""
    v = key(tag) + (0,) * (4 - len(key(tag)))
    for op, x in re.findall(r"([~<>=]+) ([\d.]+)", want):
        k = tuple(int(n) for n in x.split("."))
        low = k + (0,) * (4 - len(k))
        ok = {"=": v == low, ">=": v >= low, "~>": v >= low and v[:len(k) - 1] == k[:-1], "<": v < low}.get(op)
        if not ok:
            return False
    return bool(re.search(r"\d", want))


def try_route(r, rows, work):
    pod, v = r["pod"], r["newest"]["version"]
    if r["route"] == "vendor-source":
        lines, source = [f"pod '{pod}', '{v}'"], r["source_repo"]
    else:
        lines, source = [spec_line(r["repo"], r["newest"]["tag"], r["podspec"], pod)], None
    log = ""
    for _ in range(30):
        code, log = pod_install(podfile(lines, source), work)
        if code == 0:
            break
        need = [x.strip() for m in WANTS.finditer(log) for x in m[1].split(", ") if "(" in x] or [m[1] for m in ABSENT.finditer(log)]
        added = False
        for n in need:
            name = n.split(" ")[0]
            if any(x.startswith(f"pod '{name.split('/')[0]}'") for x in lines):
                continue
            h = helper(name, n, r, rows)
            if h and h not in lines:
                lines.append(h)
                added = True
        if not added:
            break
    lock = (work / "Podfile.lock").read_text() if (work / "Podfile.lock").exists() else ""
    got = re.search(rf"^  - \"?{re.escape(pod)}(?:/[^ ]+)? \(([^)]+)\)", lock, re.M)
    d = work / "Pods" / pod
    files = sum(1 for p in d.rglob("*") if p.is_file() and not re.match(r"(readme|license)", p.name, re.I)) if d.exists() else 0
    ok = code == 0 and bool(got) and got[1] == v and files > 0
    return {"ok": ok, "lines": lines, "source": source, "lock_version": got[1] if got else None, "files": files, "log_lines": True,
            "log": "" if ok else "\n".join(x for x in log.splitlines() if x.strip())[-1500:]}


def select(rows: dict, only: str) -> list:
    """All pods, the named ones, or with "untested" the pods with a route and no result for the versions in pods.json."""
    if only != "untested":
        names = [x.strip() for x in only.split(",") if x.strip()]
        if set(names) - set(rows):
            raise SystemExit(f"not in the list of pods that are behind: {sorted(set(names) - set(rows))}")
        return [r for r in rows.values() if not names or r["pod"] in names]
    done = json.loads((ROOT / "data/install.json").read_text())["pods"]
    old = lambda r: (done.get(r["pod"], {}).get("version"), done.get(r["pod"], {}).get("trunk")) != (r["newest"]["version"], r["trunk"]["version"])  # noqa: E731
    return [r for r in rows.values() if r["route"] in ROUTES and old(r)]


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--shard", default="0/1")
    a.add_argument("--only", default="", help='pod names separated by commas, or "untested"')
    a.add_argument("--size", type=int, default=5, help="with --plan: the most pods in one shard")
    a.add_argument("--plan", action="store_true")
    a.add_argument("--out")
    a = a.parse_args()
    i, n = map(int, a.shard.split("/"))
    rows = {r["pod"]: r for r in json.loads((ROOT / "data/pods.json").read_text())["pods"] if r["state"] == "behind"}
    todo = select(rows, a.only)
    if a.plan:
        n = -(-len(todo) // a.size)
        print(json.dumps([f"{k}/{n}" for k in range(n)]))
        return
    todo = todo[i::n]
    version = subprocess.run(["pod", "--version"], capture_output=True, text=True).stdout.split()[-1]
    out, work = {}, Path(tempfile.mkdtemp()) / "demo"
    for r in todo:
        pod, res = r["pod"], {"cocoapods": version, "version": r["newest"]["version"], "trunk": r["trunk"]["version"], "tested": time.strftime("%Y-%m-%d", time.gmtime())}
        _, log = pod_install(podfile([f"pod '{pod}', '{r['trunk']['version']}'"]), work, stop_at_download=True)
        res["control"] = bool(re.search(r"^Installing ", log, re.M))
        res["control_log"] = "" if res["control"] else log[-800:]
        code, log = pod_install(podfile([f"pod '{pod}', '{r['newest']['version']}'"]), work, stop_at_download=True)
        m = WANTS.search(log)
        res["missing"] = m[0] if m else ("resolved" if "Installing " in log else log[-800:])
        if r["route"] in ROUTES:
            t = time.time()
            res["route"] = {"kind": r["route"], **try_route(r, rows, work), "seconds": None}
            res["route"]["seconds"] = round(time.time() - t)
        out[pod] = res
        Path(a.out).write_text(json.dumps(out, indent=1))
        rt = res.get("route")
        print(f"{pod}: control={res['control']} missing={res['missing'][:140]!r} route={rt and (rt['ok'], rt['lock_version'], rt['files'], len(rt['lines']), rt['seconds'])}", flush=True)
        if rt:
            print("  the Podfile lines of the last try:", *([f"source '{rt['source']}'", f"source '{TRUNK}'"] if rt["source"] else []), *rt["lines"], sep="\n    ", flush=True)
        if rt and not rt["ok"]:
            print(rt["log"][-700:], flush=True)


if __name__ == "__main__":
    main()
