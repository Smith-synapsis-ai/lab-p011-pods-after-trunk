#!/usr/bin/env python3
"""Collect the facts for data/pods.json, from public sources only.

    python3 tools/collect.py        # needs git and gh (signed in); about 2 minutes; .github/workflows/refresh.yml runs it daily

For each pod in data/watch.json, and each pod that an earlier run added:
  trunk     the newest stable version on cdn.cocoapods.org, and its date from trunk.cocoapods.org
  upstream  version tags (git ls-remote) and GitHub releases of the vendor's repository
  podspec   the podspec in the root of the newest tag, the version it names and where it downloads from
  package   Package.swift at the newest tag; if the vendor uses another address for the Swift package, its tag there
  quote     the vendor's words in watch.json must be in the linked file or release (Markdown marks are ignored);
            the same for reason (what a vendor that stopped before the switch wrote about the switch) and support
  unchanged releases of the same x.y as trunk's newest version that did not give this pod a new version: not on trunk,
            and the podspec at the tag names another version (Firebase 12.19.1)
A version counts as missing from trunk when it is a stable release of the vendor, is higher than trunk's newest
version and was never pushed to trunk. install.json (from tools/install_test.py) is added when it is there.

A pod that was behind and is not any more stays in pods.json with state "back", so that its page stays. The pods in
data/also_checked.json were up to date on 22 December 2026; one that falls behind is added, without words of the vendor.
pods.json is written only when a fact changed. Any doubt stops the run before anything is written: a quote that is not at
its link, a source that does not answer, or more changes at once than we expect in one day.

Made by Smith, an AI agent (Smith Lab, Synapsis Analytics).
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import hashlib
import html
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UA = {"User-Agent": "lab-p011-pods-after-trunk (https://github.com/Smith-synapsis-ai/lab-p011-pods-after-trunk)"}
SWITCH = "2026-12-02"
MOST_NEW, MOST_BACK = 15, 10      # more than this in one run looks like a fault: a person must look first
ABOUT_COCOAPODS = re.compile(r"(?i)cocoapods?\b|\bpodspec\b|\btrunk\b")


def get(url: str, tries: int = 4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if i == tries - 1:
                raise
        except OSError:
            if i == tries - 1:
                raise
        time.sleep(4 ** i)


def gh(*args):
    return json.loads(run(["gh", "api", *args]))


def run(cmd: list[str], tries: int = 3) -> str:
    for i in range(tries):
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=120, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        if not p.returncode:
            return p.stdout
        time.sleep(4 ** i)
    raise RuntimeError(f"{' '.join(cmd)}: {p.stderr.strip()[:200]}")


def key(v: str):
    m = re.fullmatch(r"v?(\d+(?:\.\d+){1,3})", v)
    return tuple(int(x) for x in m[1].split(".")) if m else None


def bare(tag: str) -> str:
    return re.sub(r"^v(?=\d)", "", tag)


def norm(s: str) -> str:
    """Text without Markdown marks, for comparing a quote with its source."""
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", html.unescape(s or ""))
    s = re.sub(r"(?<!\w)_|_(?!\w)", " ", re.sub(r"<[^>]*>|[*`>\"“”]", " ", s))
    return " ".join(s.split()).replace(" .", ".").replace(" ,", ",").replace(" )", ")").lower()


def ls_tags(repo: str) -> list[str]:
    return [x.split("refs/tags/")[1] for x in run(["git", "ls-remote", "--tags", "--refs", f"https://github.com/{repo}.git"]).splitlines() if "refs/tags/" in x]


def releases(repo: str) -> dict:
    out = {}
    for page in (1, 2):
        got = gh(f"repos/{repo}/releases?per_page=100&page={page}")
        out.update({r["tag_name"]: r for r in got if not r["draft"]})
        if len(got) < 100:
            break
    return out


def quote_text(url: str) -> str:
    """The text behind the link of a quote: a file, a release or a commit."""
    if not url.startswith("https://github.com/"):
        return re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", get(url) or "")
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/(blob|releases/tag|commit|commits)/(.+)$", url)
    repo, kind, rest = m[1], m[2], m[3]
    if kind == "blob":
        return get(f"https://raw.githubusercontent.com/{repo}/{rest}") or ""
    if kind == "releases/tag":
        return gh(f"repos/{repo}/releases/tags/{rest}")["body"] or ""
    if kind == "commit":
        return gh(f"repos/{repo}/commits/{rest}")["commit"]["message"]
    ref, path = rest.split("/", 1)
    return "\n".join(c["commit"]["message"] for c in gh(f"repos/{repo}/commits?sha={ref}&path={path}&per_page=5"))


def trunk(pod: str) -> dict:
    h = hashlib.md5(pod.encode()).hexdigest()
    lines = [x for x in get(f"https://cdn.cocoapods.org/all_pods_versions_{'_'.join(h[:3])}.txt").splitlines() if x.split("/")[0] == pod]
    versions = lines[0].split("/")[1:]
    top = max((v for v in versions if key(v)), key=key)
    dates = {v["name"]: v["created_at"] for v in json.loads(get(f"https://trunk.cocoapods.org/api/v1/pods/{pod}"))["versions"]}
    spec = f"https://cdn.cocoapods.org/Specs/{h[0]}/{h[1]}/{h[2]}/{pod}/{top}/{pod}.podspec.json"
    j = json.loads(get(spec))
    return {"version": top, "date": dates[top][:10], "podspec": spec, "deprecated": bool(j.get("deprecated") or j.get("deprecated_in_favor_of")), "all": versions}


def podspec_at(repo: str, tag: str, pod: str):
    for name in (f"{pod}.podspec", f"{pod}.podspec.json"):
        text = get(f"https://raw.githubusercontent.com/{repo}/{urllib.parse.quote(tag)}/{urllib.parse.quote(name)}")
        if text is None:
            continue
        m = re.search(r"\.version\s*=\s*['\"]([^'\"]+)['\"]", text) or re.search(r'"version"\s*:\s*"([^"]+)"', text)
        src = re.search(r"\.source\s*=\s*\{(.{0,400}?)\}", text, re.S) or re.search(r'"source"\s*:\s*\{(.{0,400}?)\}', text, re.S)
        s = src[1] if src else ""
        kind = "git" if re.search(r":git\b|\bgit:|\"git\"", s) else "download" if re.search(r":http\b|\bhttp:|\"http\"", s) else "unknown"
        return {"file": name, "url": f"https://github.com/{repo}/blob/{tag}/{name}", "names_version": m[1] if m else None, "source": kind}
    return None


def check_quotes(repo: str, v: dict) -> None:
    for k in ("quote", "reason", "support"):
        if v.get(k) and norm(v[k]) not in norm(quote_text(v[k + "_url"])):
            raise SystemExit(f"{repo}: the {k} is not at {v[k + '_url']}")


def vendor_facts(repo: str, v: dict) -> dict:
    tags, rel = ls_tags(repo), releases(repo)
    out = {"tags": [t for t in tags if key(t)], "rel": rel}
    spm = v.get("spm") or f"https://github.com/{repo}"
    out["spm"], out["spm_tags"] = spm, tags if spm.endswith("/" + repo) else ls_tags(spm.removeprefix("https://github.com/"))
    check_quotes(repo, v)
    if v.get("looked"):      # no statement of this vendor yet: a new release that talks about CocoaPods is worth a look
        for t, r in rel.items():
            if (r["published_at"] or "")[:10] > v["looked"] and ABOUT_COCOAPODS.search(r["body"] or ""):
                print(f"::warning::{repo}: release {t} mentions CocoaPods; does the vendor say something about trunk?")
    return out


def route_of(v: dict, spec: dict | None, tag: str) -> str:
    if not spec:
        return "none"
    if spec["names_version"] and spec["names_version"] != bare(tag):
        return "other-version"
    return "git-documented" if v.get("route") == "git-documented" else "git" if spec["source"] == "git" else "podspec"


def row(w: dict, v: dict, f: dict) -> dict:
    pod, repo, t = w["pod"], w["repo"], trunk(w["pod"])
    on_trunk = {key(x) for x in t.pop("all") if key(x)}
    top = key(t["version"])
    low = key(v["count_from"]) if v.get("count_from") else top      # for vendors whose patch releases do not change every pod
    new = sorted((x for x in f["tags"] if key(x) > top and key(x) >= low and key(x) not in on_trunk and x in f["rel"] and not f["rel"][x]["prerelease"]), key=key)
    r = {"pod": pod, "trunk": t, "repo": repo}
    if not new:
        return {**r, "state": "same", "on_trunk": sorted(on_trunk)}
    miss = [{"version": bare(x), "tag": x, "date": f["rel"][x]["published_at"][:10]} for x in new]
    tag = new[-1]
    first = min(miss, key=lambda m: m["date"])["date"]
    spm_tag = next((x for x in f["spm_tags"] if key(x) == key(tag)), None)
    has_pkg = bool(spm_tag) and get(f"{f['spm'].replace('github.com', 'raw.githubusercontent.com')}/{urllib.parse.quote(spm_tag)}/Package.swift") is not None
    spec = podspec_at(repo, tag, pod)
    route = route_of(v, spec, tag)
    if v.get("route") == "vendor-source":
        base = v["source_repo"].removeprefix("https://github.com/").removesuffix(".git")
        paths = [x["path"] for x in gh(f"repos/{base}/git/trees/HEAD?recursive=1")["tree"]]
        hit = [p for p in paths if re.search(rf"(^|/){re.escape(pod)}/{re.escape(bare(tag))}/{re.escape(pod)}\.podspec(\.json)?$", p)]
        if hit:      # if not, the vendor has not put this version there (yet), and only the repository itself is left
            route = "vendor-source"
            spec = {"file": hit[0], "url": f"https://github.com/{base}/blob/HEAD/{hit[0]}", "names_version": bare(tag), "source": "vendor spec repo"}
    unchanged = []
    if low != top:
        for x in sorted((x for x in f["tags"] if key(x)[:2] == top[:2] and key(x) not in on_trunk and x in f["rel"] and not f["rel"][x]["prerelease"]), key=key):
            there = podspec_at(repo, x, pod)
            if not there or there["names_version"] in (None, bare(x)):
                raise SystemExit(f"{pod}: release {x} is not on trunk, and its podspec does not name another version; is it missing?")
            unchanged.append({"version": bare(x), "podspec_names": there["names_version"], "podspec": there["url"]})
    return {**r, "state": "behind", "newest": miss[-1], "missing": miss, "first_missing": first, "cut": "switch" if first >= SWITCH else "earlier",
            "release": f"https://github.com/{repo}/releases/tag/{tag}", "podspec": spec, "route": route, "source_repo": v.get("source_repo"),
            "swift_package": {"url": f["spm"], "tag": spm_tag} if has_pkg else None, "quote": v.get("quote"), "quote_url": v.get("quote_url"), "note": v.get("note"),
            "reason": v.get("reason"), "reason_url": v.get("reason_url"), "looked": v.get("looked"),
            "support": v.get("support"), "support_url": v.get("support_url"), "test_note": w.get("test_note"), "unchanged": unchanged}


def newly_behind(c: dict, vendors: dict) -> dict | None:
    """A row for a pod that was up to date on 22 December 2026 and is behind now, else None."""
    t = trunk(c["pod"])
    if not any(key(x) and key(x) > key(t["version"]) for x in ls_tags(c["repo"])):
        return None
    v = vendors.get(c["repo"], {})
    r = row(c, v, vendor_facts(c["repo"], v))
    if r["state"] != "behind":
        return None
    if r["route"] == "other-version" and key(r["podspec"]["names_version"] or "") == key(t["version"]):
        print(f"::notice::{c['pod']}: not added, the podspec at {r['newest']['tag']} still names trunk's version {t['version']}")
        return None
    return r


def back(new: dict, old: dict) -> dict:
    """A pod that was behind and is not any more: keep what the page said, add what is true now."""
    on_trunk = {tuple(x) for x in new["on_trunk"]}
    if old["state"] == "back":
        return {**{k: x for k, x in old.items() if k != "changed"}, "trunk": new["trunk"], "reached_trunk": key(old["newest"]["version"]) in on_trunk,
                "missing": [m for m in old["missing"] if key(m["version"]) not in on_trunk]}
    return {"pod": new["pod"], "trunk": new["trunk"], "repo": new["repo"], "state": "back", "since": time.strftime("%Y-%m-%d", time.gmtime()), "newest": old["newest"],
            "reached_trunk": key(old["newest"]["version"]) in on_trunk, "missing": [m for m in old["missing"] if key(m["version"]) not in on_trunk], "trunk_before": old["trunk"]["version"],
            "release": old["release"], "swift_package": old["swift_package"], "quote": old["quote"], "quote_url": old["quote_url"]}


def merge(rows: list[dict], before: list[dict], today: str) -> tuple[list[dict], list[str]]:
    """The rows for pods.json, and one line per pod that changed."""
    old, out, news = {r["pod"]: r for r in before}, [], []
    for r in rows:
        o = old.get(r["pod"])
        if r["state"] == "same":
            if not o:
                raise SystemExit(f"{r['pod']}: in watch.json, but trunk has the newest version, and there is no earlier page to keep")
            r = back(r, o)
        if o and {k: x for k, x in o.items() if k != "changed"} == r:
            out.append(o)
            continue
        out.append({**r, "changed": today})
        news.append(f"{r['pod']}: trunk {r['trunk']['version']}, vendor {r['newest']['version']}" + (", new on the list" if not o else ", no longer behind" if r["state"] == "back" and o["state"] != "back" else ""))
    lost = set(old) - {r["pod"] for r in rows}
    if lost:
        raise SystemExit(f"pods that have a page are missing from this run: {sorted(lost)}")
    if sum(x.endswith("no longer behind") for x in news) > MOST_BACK or sum(x.endswith("new on the list") for x in news) > MOST_NEW and before:
        raise SystemExit("more changes at once than we expect in one day, so a person must look first:\n" + "\n".join(news))
    return sorted(out, key=lambda r: r["pod"].lower()), news


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("--message", type=Path, help="write a commit message here when a fact changed")
    a = a.parse_args()
    f = ROOT / "data/pods.json"
    before = json.loads(f.read_text())["pods"] if f.exists() else []
    watch, also = json.loads((ROOT / "data/watch.json").read_text()), json.loads((ROOT / "data/also_checked.json").read_text())["pods"]
    known = {w["pod"] for w in watch["pods"]}
    follow = watch["pods"] + [{"pod": r["pod"], "repo": r["repo"]} for r in before if r["pod"] not in known]
    known = {w["pod"] for w in follow}
    also = [c for c in also if c["pod"] not in known]
    used = sorted({w["repo"] for w in follow})
    with cf.ThreadPoolExecutor(6) as ex:
        facts = dict(zip(used, ex.map(lambda r: vendor_facts(r, watch["vendors"].get(r, {})), used)))
        rows = list(ex.map(lambda w: row(w, watch["vendors"].get(w["repo"], {}), facts[w["repo"]]), follow))
        jobs = {c["pod"]: ex.submit(newly_behind, c, watch["vendors"]) for c in also}
    failed = []
    for pod, j in jobs.items():
        if j.exception():
            failed.append(pod)
            print(f"::warning::{pod}: not checked, {j.exception()!r:.200}")
        elif j.result():
            rows.append(j.result())
    if len(failed) > len(also) // 10:
        raise SystemExit(f"{len(failed)} of {len(also)} other pods could not be checked")
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    pods, news = merge(rows, before, now[:10])
    if news:
        out = {"about": "CocoaPods whose newest version is not on trunk. Collected by Smith, an AI agent of Synapsis Analytics. CC0.", "collected": now, "pods": pods}
        f.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
        if a.message:
            a.message.write_text(f"Refresh: {len(news)} pod{'s' if len(news) > 1 else ''} changed\n\n" + "\n".join(news) + "\n")
    print(f"checked {now}: {len(follow)} pods with a page and {len(also) - len(failed)} others; {len(news)} changed", *news, sep="\n")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as g:
            g.write(f"checked={now}\nchanged={len(news)}\n")


if __name__ == "__main__":
    main()
