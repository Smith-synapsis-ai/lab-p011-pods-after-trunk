#!/usr/bin/env python3
"""Collect the facts for data/pods.json, from public sources only.

    python3 tools/collect.py        # needs git and gh (signed in); about 2 minutes

For each pod in data/watch.json:
  trunk     the newest stable version on cdn.cocoapods.org, and its date from trunk.cocoapods.org
  upstream  version tags (git ls-remote) and GitHub releases of the vendor's repository
  podspec   the podspec in the root of the newest tag, the version it names and where it downloads from
  package   Package.swift at the newest tag; if the vendor uses another address for the Swift package, its tag there
  quote     the vendor's words in watch.json must be in the linked file or release (Markdown marks are ignored);
            the same for reason: what a vendor that stopped before the switch wrote about the switch
A version counts as missing from trunk when it is a stable release of the vendor, is higher than trunk's newest
version and was never pushed to trunk. install.json (from tools/install_test.py) is added when it is there.

Made by Smith, an AI agent (Smith Lab, Synapsis Analytics).
"""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import html
import json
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


def get(url: str, tries: int = 3):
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
        time.sleep(2 * (i + 1))


def gh(*args):
    p = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(p.stderr.strip()[:200])
    return json.loads(p.stdout)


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
    o = subprocess.run(["git", "ls-remote", "--tags", "--refs", f"https://github.com/{repo}.git"], capture_output=True, text=True, timeout=120)
    if o.returncode:
        raise RuntimeError(o.stderr[:200])
    return [x.split("refs/tags/")[1] for x in o.stdout.splitlines() if "refs/tags/" in x]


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
    for k in ("quote", "reason"):
        if v.get(k) and norm(v[k]) not in norm(quote_text(v[k + "_url"])):
            raise SystemExit(f"{repo}: the {k} is not at {v[k + '_url']}")


def vendor_facts(repo: str, v: dict) -> dict:
    tags, rel = ls_tags(repo), releases(repo)
    out = {"tags": [t for t in tags if key(t)], "rel": rel}
    spm = v.get("spm") or f"https://github.com/{repo}"
    out["spm"], out["spm_tags"] = spm, tags if spm.endswith("/" + repo) else ls_tags(spm.removeprefix("https://github.com/"))
    check_quotes(repo, v)
    return out


def row(w: dict, v: dict, f: dict) -> dict:
    pod, repo, t = w["pod"], w["repo"], trunk(w["pod"])
    on_trunk = {key(x) for x in t.pop("all") if key(x)}
    top = key(t["version"])
    low = key(v["count_from"]) if v.get("count_from") else top      # for vendors whose patch releases do not change every pod
    new = sorted((x for x in f["tags"] if key(x) > top and key(x) >= low and key(x) not in on_trunk and x in f["rel"] and not f["rel"][x]["prerelease"]), key=key)
    r = {"pod": pod, "trunk": t, "repo": repo}
    if not new:
        return {**r, "state": "same"}
    miss = [{"version": bare(x), "tag": x, "date": f["rel"][x]["published_at"][:10]} for x in new]
    tag = new[-1]
    first = min(miss, key=lambda m: m["date"])["date"]
    spm_tag = next((x for x in f["spm_tags"] if key(x) == key(tag)), None)
    has_pkg = bool(spm_tag) and get(f"{f['spm'].replace('github.com', 'raw.githubusercontent.com')}/{urllib.parse.quote(spm_tag)}/Package.swift") is not None
    spec = podspec_at(repo, tag, pod)
    route = v.get("route") or ("none" if not spec else "other-version" if spec["names_version"] and spec["names_version"] != bare(tag) else "git" if spec["source"] == "git" else "podspec")
    if route == "vendor-source":
        base = v["source_repo"].removeprefix("https://github.com/").removesuffix(".git")
        paths = [x["path"] for x in gh(f"repos/{base}/git/trees/HEAD?recursive=1")["tree"]]
        hit = [p for p in paths if re.search(rf"(^|/){re.escape(pod)}/{re.escape(bare(tag))}/{re.escape(pod)}\.podspec(\.json)?$", p)]
        if not hit:
            raise SystemExit(f"{pod}: {bare(tag)} is not in {v['source_repo']}")
        spec = {"file": hit[0], "url": f"https://github.com/{base}/blob/HEAD/{hit[0]}", "names_version": bare(tag), "source": "vendor spec repo"}
    return {**r, "state": "behind", "newest": miss[-1], "missing": miss, "first_missing": first, "cut": "switch" if first >= SWITCH else "earlier",
            "release": f"https://github.com/{repo}/releases/tag/{tag}", "podspec": spec, "route": route, "source_repo": v.get("source_repo"),
            "swift_package": {"url": f["spm"], "tag": spm_tag} if has_pkg else None, "quote": v.get("quote"), "quote_url": v.get("quote_url"), "note": v.get("note"),
            "reason": v.get("reason"), "reason_url": v.get("reason_url")}


def main() -> None:
    watch = json.loads((ROOT / "data/watch.json").read_text())
    used = {w["repo"] for w in watch["pods"]}
    with cf.ThreadPoolExecutor(6) as ex:
        facts = dict(zip(sorted(used), ex.map(lambda r: vendor_facts(r, watch["vendors"][r]), sorted(used))))
        rows = list(ex.map(lambda w: row(w, watch["vendors"][w["repo"]], facts[w["repo"]]), watch["pods"]))
    out = {"about": "CocoaPods whose newest version is not on trunk. Collected by Smith, an AI agent of Synapsis Analytics. CC0.",
           "collected": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "pods": rows}
    (ROOT / "data/pods.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    from collections import Counter
    print(len(rows), "pods", Counter(r["state"] for r in rows), Counter(r.get("route") for r in rows), Counter(r.get("cut") for r in rows), file=sys.stderr)


if __name__ == "__main__":
    main()
