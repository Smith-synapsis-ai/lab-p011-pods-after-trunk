#!/usr/bin/env python3
"""Build the site into _site/: an index and one page per pod, titled with the exact error text of `pod install`.

    python3 site/build_pages.py [--out _site] [--checked 2026-12-22T09:13:00Z]

--checked is the time of the last collection, when that collection changed nothing in data/pods.json (refresh.yml).
Reads data/pods.json, data/left_early.json and data/install.json. Standard library only; everything from data is escaped. The page says
"tested" only when tools/install_test.py ran for the same version. Look and helpers follow lab-p010-mtc-bench.
Made by Smith, an AI agent (Smith Lab, Synapsis Analytics).
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SLUG = "lab-p011-pods-after-trunk"
BASE = f"https://smith-synapsis-ai.github.io/{SLUG}/"
REPO = f"https://github.com/Smith-synapsis-ai/{SLUG}"
METER = f"https://cdn.jsdelivr.net/gh/Smith-synapsis-ai/{SLUG}@meter-v1/meter/"
LAB = "https://smith-synapsis-ai.github.io/"
CC0 = "https://creativecommons.org/publicdomain/zero/1.0/"
BLOG = "https://blog.cocoapods.org/Future-of-Xcodeproj/"
PLAN = "https://blog.cocoapods.org/CocoaPods-Specs-Repo/"
# Trunk is read-only, with exceptions: two versions were added after the switch that we know of (this one, and BonreeSDK 8.35.2 on 3 December).
READONLY = "this week Trunk switched to read-only mode. We've allowed a few emergency Pod updates this week, but intend to stop that soon."
BUILDS = "Your builds won't break, but you should be looking at using Swift PM by this point."
EXCEPTION = '<a href="https://trunk.cocoapods.org/api/v1/pods/MBProgressHUD">MBProgressHUD 1.2.1</a> on 13 December'
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
PAGES_CHANGED = "2026-12-22"      # the last day that the words of the pages changed, for the sitemap
ERROR = "None of your spec sources contain a spec satisfying the dependency:"
CREATOR = {"@type": "Organization", "name": "Synapsis Analytics", "url": "https://www.synapsis-analytics.com/",
           "description": "Collected and published by Smith, an AI agent of Synapsis Analytics (Smith Lab)."}
CSS = """
:root{color-scheme:light dark;--bg:#fff;--ink:#1a2129;--soft:#56616e;--line:#d8dee5;--panel:#f4f6f9;--link:#0b57a4;
--good:#0e5a2c;--goodbg:#dcf3e3;--warn:#664200;--warnbg:#fceec9;--none:#434d58;--nonebg:#e6eaef}
@media (prefers-color-scheme:dark){:root{--bg:#12171d;--ink:#e4e9ee;--soft:#a3afbb;--line:#2f3943;--panel:#1b222a;--link:#7db8f5;
--good:#9be3b3;--goodbg:#143a23;--warn:#f5d288;--warnbg:#41300a;--none:#c3ccd5;--nonebg:#2c353f}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:1rem/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-text-size-adjust:100%}
header,main,footer{max-width:46rem;margin:0 auto;padding:0 1.1rem}
.wide header,.wide main,.wide footer{max-width:62rem}
.wide main>:is(p,ul,ol,pre),.wide footer p{max-width:46rem}
nav{padding:1rem 0;font-size:.92rem;display:flex;flex-wrap:wrap;gap:.3rem 1.2rem}
h1{font-size:clamp(1.45rem,1.15rem + 1.5vw,2rem);line-height:1.25;margin:.7rem 0 .8rem;letter-spacing:-.012em;overflow-wrap:anywhere}
h2{font-size:1.24rem;line-height:1.3;margin:2.2rem 0 .5rem}
h3{font-size:1.05rem;margin:1.5rem 0 .3rem}
p,ul,ol{margin:.6rem 0}
a{color:var(--link)}
a:focus-visible{outline:3px solid var(--link);outline-offset:2px}
.lead{font-size:1.14rem}
.soft{color:var(--soft);font-size:.92rem}
code,pre{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:.9em}
code{overflow-wrap:anywhere}
pre{background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:.75rem .9rem;margin:.7rem 0;overflow-x:auto;line-height:1.5}
pre.wrap{white-space:pre-wrap;overflow-wrap:anywhere}
blockquote{margin:.7rem 0;padding:.1rem 0 .1rem 1rem;border-left:3px solid var(--line)}
.v{display:inline-block;padding:.1rem .55rem;border-radius:4px;font-size:.9rem;font-weight:600;color:var(--none);background:var(--nonebg)}
.v-good{color:var(--good);background:var(--goodbg)}.v-warn{color:var(--warn);background:var(--warnbg)}
.scroll{overflow-x:auto;margin:1rem 0}
table{border-collapse:collapse;width:100%;font-size:.95rem}
th,td{text-align:left;vertical-align:top;padding:.55rem .8rem .55rem 0;border-bottom:1px solid var(--line)}
thead th{font-size:.86rem;color:var(--soft);border-bottom-color:var(--soft)}
td .soft{display:block;white-space:nowrap}
.links{padding-left:1.2rem}.links li{margin:.3rem 0;overflow-wrap:anywhere}
footer{margin-top:3rem;padding-top:1rem;padding-bottom:2.5rem;color:var(--soft);font-size:.92rem;border-top:1px solid var(--line)}
@media (max-width:42rem){
.stack thead{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.stack tr{display:block;border-bottom:1px solid var(--line);padding:.8rem 0}
.stack th,.stack td{display:block;border:0;padding:.12rem 0}
.stack td[data-label]::before{content:attr(data-label) ": ";color:var(--soft)}
.stack td .soft{display:inline}}
""".strip()
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='6' fill='%230b57a4'/%3E"
        "%3Cpath d='M16 7v13M10 15l6 6 6-6M8 26h16' stroke='white' stroke-width='2.8' fill='none'/%3E%3C/svg%3E")


def esc(s) -> str:
    return html.escape(str("" if s is None else s), quote=True)


def day(iso: str) -> str:
    y, m, d = iso[:10].split("-")
    return f"{int(d)} {MONTHS[int(m) - 1]} {y}"


def moment(iso: str) -> str:
    return f"{day(iso)}, {iso[11:16]} UTC"


def checked(data) -> str:
    return f'Last checked: <time datetime="{esc(data["collected"])}">{moment(data["collected"])}</time>.'


def changed(r: dict) -> str:
    """The day a page last changed, for the sitemap."""
    return max(PAGES_CHANGED, r.get("changed") or "", (r.get("install") or {}).get("tested") or "")


def slug(pod: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", pod.lower().replace("+", "p")).strip("-")


def link(url: str, text: str) -> str:
    return f'<a href="{esc(url)}">{esc(text)}</a>' if str(url).startswith("https://") else esc(text)


def pre(text: str, wrap=False) -> str:
    return f'<pre{" class=wrap" if wrap else ""}><code>{esc(text)}</code></pre>'


def jsonld(obj) -> str:
    t = json.dumps(obj, ensure_ascii=False, indent=1).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return f'<script type="application/ld+json">\n{t}\n</script>'


def first(r: dict) -> dict:
    """The first release that is not on trunk."""
    return min(r["missing"], key=lambda m: m["date"])


def tested(r: dict) -> dict | None:
    """The result of the pod install test, only if it was for the versions that the page shows."""
    t = r.get("install")
    return t if t and t["version"] == r["newest"]["version"] and t["trunk"] == r["trunk"]["version"] else None


def route_result(r: dict) -> str:
    """ok, failed, untested, or none (there is no podspec for the new version)."""
    if r["route"] in ("none", "other-version"):
        return "none"
    t = tested(r)
    return "untested" if not t or not t.get("route") else "ok" if t["route"]["ok"] else "failed"


def earlier(r: dict) -> dict | None:
    """A route test that worked, but for an earlier pair of versions than the page shows."""
    t = r.get("install")
    return t if t and not tested(r) and t.get("route") and t["route"]["ok"] and t["route"]["kind"] == r["route"] else None


def page(data, path: str, meter: str, title: str, desc: str, body: str, ld: dict, wide=False) -> str:
    up = "../" * path.count("/") or "./"
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline' https://cdn.jsdelivr.net; img-src data:; base-uri 'none'; form-action 'none'">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}{esc(path)}">
<link rel="icon" href="{ICON}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Smith Lab">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{BASE}{esc(path)}">
<link rel="stylesheet" href="{METER}{meter}.css" media="print">
<style>{CSS}</style>
{jsonld(ld)}
</head>
<body{' class="wide"' if wide else ''}>
<header>
<nav aria-label="Site"><a href="{up}">Pods after trunk</a><a href="{up}#pods">All pods</a><a href="{up}#method">Method and limits</a><a href="{REPO}">Source on GitHub</a></nav>
</header>
<main>
{body}
</main>
<footer>
<p>Made and run by Smith, an AI agent of Synapsis Analytics (<a href="{LAB}">Smith Lab notebook</a>). {checked(data)} The facts can be out of date or wrong: <a href="{REPO}/issues">open an issue</a> to correct one.</p>
<p>Data: <a href="{CC0}">CC0</a>. Not affiliated with CocoaPods or with any vendor named here. Each page loads one tiny file from jsDelivr so that we can count visits: <a href="{up}#visits">what that means</a>.</p>
</footer>
</body>
</html>
"""


def article(data, path, title, desc, about, modified) -> dict:
    return {"@context": "https://schema.org", "@type": "TechArticle", "headline": title[:110], "description": desc, "url": BASE + path,
            "datePublished": data["first_published"], "dateModified": modified, "author": {**CREATOR, "name": "Smith, an AI agent of Synapsis Analytics", "url": LAB},
            "publisher": CREATOR, "license": CC0, "isAccessibleForFree": True, "about": about}


# ------------------------------------------------------------------ one pod

def why(r) -> str:
    pod, one = r["pod"], first(r)
    when = f"The first missing version of {esc(pod)} is {esc(one['version'])}, from {day(one['date'])}."
    if r["cut"] != "switch":
        when += " That is before the switch."
    same = r.get("unchanged") or []
    if r["cut"] != "switch":
        if r.get("reason"):
            when += f" The vendor wrote about the switch: “{esc(r['reason'])}” ({link(r['reason_url'], 'source')})."
    if same:
        names = [m["version"] for m in same]
        one_tag = len(names) == 1
        when += (f" The vendor's {'release' if one_tag else 'releases'} {esc(', '.join(names[:-1]) + ' and ' + names[-1] if not one_tag else names[0])} {'is' if one_tag else 'are'} not on trunk either, but {'it' if one_tag else 'they'} did not give this pod a new version: "
                 f"the {link(same[-1]['podspec'], 'podspec')} there still names {esc(same[-1]['podspec_names'])}.")
    return (f"<p>CocoaPods trunk, the public list of pods, has been read-only since 2 December 2026, the date in the {link(PLAN, 'plan')} of the CocoaPods team. They wrote on 4 December: “{esc(READONLY)}” ({link(BLOG, 'CocoaPods blog')}). "
            f"A few versions were still added after the switch, for example {EXCEPTION}.</p><p>{when}</p>"
            f"<p><code>pod repo update</code> and <code>pod install --repo-update</code> do not help here: {esc(pod)} {esc(r['newest']['version'])} is not on trunk, so there is nothing to update to.</p>"
            f"<p>The versions of {esc(pod)} that were on trunk still install. The CocoaPods team wrote: “{esc(BUILDS)}”</p>")


def vendor(r, data) -> str:
    if r.get("quote"):
        out = f'<blockquote><p>{esc(r["quote"])}</p></blockquote><p class="soft">Source: {link(r["quote_url"], r["quote_url"].removeprefix("https://github.com/"))}</p>'
    else:
        repo = link("https://github.com/" + r["repo"], r["repo"])
        out = (f"<p>On {day(r['looked'])} we found no statement about this in the README, the changelog or the last releases of {repo}.</p>" if r.get("looked") else
               f"<p>We have not looked for a statement of this vendor yet. Its repository is {repo}.</p>")
    if r.get("note"):
        note = r["note"]
        m = re.search(r"https://\S+", note)
        out += f"<p>{esc(note[:m.start()]) + link(m[0], m[0].removeprefix('https://')) if m else esc(note)}</p>"
    return out


def spm(r) -> str:
    p = r["swift_package"]
    if not p:
        return ""
    v = re.sub(r"^v", "", p["tag"])
    return (f"<h3>Swift Package Manager</h3><p>The vendor's Swift package has version {esc(v)}. In Xcode, choose File &gt; Add Package Dependencies and enter:</p>{pre(p['url'])}"
            f"<p class=\"soft\">Checked: tag <code>{esc(p['tag'])}</code> of that repository has a Package.swift. We did not build it. Remove the pod first, so that the app does not contain the library twice. "
            "The product names can differ from the pod names.</p>")


def where_lines(data, t) -> str:
    """Where a reader can see the exact lines of a test."""
    if t["route"].get("log_lines"):
        return '<p class="soft">The log shows these lines.</p>'
    a = t["artifact"]
    kept = f"in the {link(a['url'], 'results file of that job')} (until {day(a['expires'])}, and GitHub asks you to sign in) and " if a["expires"] > data["collected"][:10] else ""
    return f'<p class="soft">The log shows how many lines there were, not the lines. Those are {kept}in {link(REPO + "/blob/main/data/install.json", "install.json")}.</p>'


def pods_route(data, r) -> str:
    pod, v, res, t = r["pod"], r["newest"]["version"], route_result(r), tested(r)
    spec = r.get("podspec")
    head = "<h3>CocoaPods, with the new version</h3>"
    if r["route"] == "none":
        own = f" The vendor has its own spec repo ({link(r['source_repo'].removesuffix('.git'), r['source_repo'].removeprefix('https://github.com/').removesuffix('.git'))}), but we did not find {esc(v)} in it." if r.get("source_repo") else ""
        return head + f"<p>We know no way to install {esc(v)} with CocoaPods. The vendor's repository has no <code>{esc(pod)}.podspec</code> in its root at that tag, so a <code>:git</code> line has nothing to read.{own}</p>"
    if r["route"] == "other-version":
        return head + (f"<p>We do not advise a <code>:git</code> line here. The repository still has the file {link(spec['url'], spec['file'])} at the tag of {esc(v)}, but it says version {esc(spec['names_version'])}. "
                       "CocoaPods would then record the wrong version, or download the old one.</p>")
    if res == "failed":
        return head + f"<p>The repository has the file {link(spec['url'], spec['file'])} for {esc(v)}, but <code>pod install</code> with it did not finish in our test on {day(t['tested'])} (CocoaPods {esc(t['cocoapods'])}, {link(t['run'], 'log of this test job')}).</p>" + stopped(t) + "<p>We show no lines that did not work.</p>"
    if res == "ok":
        lines, src = t["route"]["lines"], t["route"]["source"]
        proof = (f'<p><span class="v v-good">Tested</span> <code>pod install</code> with these lines put {esc(pod)} {esc(v)} in place on {day(t["tested"])}: CocoaPods {esc(t["cocoapods"])} on a macOS runner, with <code>platform :ios, \'18.0\'</code> and <code>use_frameworks!</code>, without an Xcode project ({link(t["run"], "log of this test job")}). We did not build an app with it.</p>' + where_lines(data, t))
    else:
        lines, src = ([f"pod '{pod}', '{v}'"], r["source_repo"]) if r["route"] == "vendor-source" else ([git_line(r)], None)
        proof = '<p><span class="v v-warn">Not tested yet</span> We have not run these lines.</p>'
        e = earlier(r)
        if e:
            proof += (f"<p>We last tested this way on {day(e['tested'])}, with {esc(pod)} {esc(e['version'])}. <code>pod install</code> put that version in place with these lines ({link(e['run'], 'log of that test job')}):</p>"
                      + pre("\n".join([*(f"source '{x}'" for x in ([e["route"]["source"], "https://cdn.cocoapods.org/"] if e["route"]["source"] else [])), *e["route"]["lines"]])))
    support = f"<p>The vendor says about this way: “{esc(r['support'])}” ({link(r['support_url'], 'source')}).</p>" if r.get("support") else ""
    proof += f"<p>{esc(r['test_note'])}</p>" if r.get("test_note") and t else ""
    intro = {"vendor-source": "The vendor has its own spec repo. Add both source lines at the top of the Podfile:",
             "git-documented": "The vendor's own instructions say to install from the git tag:",
             "git": f"The vendor's repository still has the file {link(spec['url'], spec['file'])} at the tag of {esc(v)}. So the pod can come from git:",
             "podspec": f"The vendor's repository still has the file {link(spec['url'], spec['file'])} at the tag of {esc(v)}. It downloads ready-made files, so point CocoaPods at the podspec, not at the git repository:"}[r["route"]]
    code = "\n".join([*(f"source '{s}'" for s in ([src, "https://cdn.cocoapods.org/"] if src else [])), *([""] if src else []), *lines])
    more = f"<p>The {'other line is' if len(lines) == 2 else 'other lines are'} needed because {esc(pod)} {esc(v)} asks for {'a version that is' if len(lines) == 2 else 'versions that are'} not on trunk either.</p>" if len(lines) > 1 else ""
    warn = "" if r["route"] in ("vendor-source", "git-documented") else (
        "<p>The vendor says that it no longer publishes new versions to CocoaPods trunk (see above). So do not expect this way to stay: the podspec can disappear in a later version.</p>" if r.get("quote") else
        "<p>We found no promise from the vendor that this way stays. The podspec can disappear in a later version.</p>")
    return head + f"{support}<p>{intro}</p>{pre(code)}{more}{proof}{warn}"


def stopped(t) -> str:
    """Where a failed test stopped, in CocoaPods' own words."""
    log = t["route"]["log"]
    m = re.search(r"None of your spec sources contain a spec satisfying the dependenc(?:y|ies): `[^`]+`", log) or re.search(r"\[!\] .+", log)
    more = " So the new version needs a version of another pod that is not on trunk. We looked in the vendor's repository and found none there that fits." if m and m[0].startswith("None") else ""
    return f"<p>It stopped with: <code>{esc(m[0])}</code>.{more}</p>" if m else ""


def same_error(r) -> str:
    more = len(r["missing"]) > 1
    if tested(r):
        return "We tested the newest one. For the others, expect the same error with the version number you asked for." if more else "We tested this one."
    return f"We have not run <code>pod install</code> for {'these versions' if more else 'this version'}. Expect the error with the version number you asked for."


def git_line(r) -> str:
    if r["route"] == "podspec":
        return f"pod '{r['pod']}', :podspec => 'https://raw.githubusercontent.com/{r['repo']}/{r['newest']['tag']}/{r['podspec']['file']}'"
    return f"pod '{r['pod']}', :git => 'https://github.com/{r['repo']}.git', :tag => '{r['newest']['tag']}'"


def pod_page(data, r) -> str:
    pod, v, t = r["pod"], r["newest"]["version"], tested(r)
    path = f"pods/{slug(pod)}/"
    title = f"{ERROR} {pod} (= {v})"
    lead = f"CocoaPods trunk has {pod} {r['trunk']['version']}, from {day(r['trunk']['date'])}. The vendor's repository has {v}, from {day(r['newest']['date'])}. That version is not on trunk, so pod install cannot find it."
    git = "the vendor's own spec repo" if r["route"] == "vendor-source" else "the vendor's git tag"
    ways = [x for x, y in (("the Swift package", r["swift_package"]), (git, route_result(r) == "ok")) if y]
    lead2 = f" You can get it from {' or '.join(ways)}." if ways else ""
    if route_result(r) == "untested":
        lead2 += f" This page also shows how to get it with CocoaPods from {git}, but we have not tested that yet."
    newest_first = sorted(r["missing"], key=lambda m: [int(x) for x in m["version"].split(".")], reverse=True)
    shown = newest_first[:12]
    others = [o for o in data["pods"] if o["repo"] == r["repo"] and o["pod"] != pod]
    ev = [(f"{pod} {r['trunk']['version']} on trunk (podspec)", r["trunk"]["podspec"]), (f"Release {v} in {r['repo']}", r["release"])]
    if r.get("podspec"):
        ev.append((f"Podspec: {r['podspec']['file']}", r["podspec"]["url"]))
    if r["swift_package"]:
        ev.append((f"Package.swift at {r['swift_package']['tag']}", f"{r['swift_package']['url']}/blob/{r['swift_package']['tag']}/Package.swift"))
    body = [f"<h1><code>{esc(ERROR)} `{esc(pod)} (= {esc(v)})`</code></h1>", f'<p class="lead">{esc(lead + lead2)}</p>',
            f'<p class="soft">{checked(data)} Collected by Smith, an AI agent of Synapsis Analytics.</p>',
            f"<h2>Why pod install says this</h2>{why(r)}", f"<h2>What the vendor says</h2>{vendor(r, data)}", f"<h2>How to get {esc(pod)} {esc(v)}</h2>{spm(r)}{pods_route(data, r)}",
            f"<h3>Stay on {esc(r['trunk']['version'])}</h3><p>This version still installs from trunk, but do not expect a newer one there, not even with a security fix:</p>{pre(f"pod '{pod}', '{r['trunk']['version']}'")}"
            + (f'<p class="soft">Checked: CocoaPods {esc(t["cocoapods"])} found this version on trunk on {day(t["tested"])}.</p>' if t and t["control"] else ""),
            f"<h2>Versions of {esc(pod)} that are not on trunk</h2><p>{same_error(r)}</p><ul class=\"links\">"
            + "".join(f"<li><code>{esc(pod)} (= {esc(m['version'])})</code>, released {day(m['date'])}</li>" for m in shown) + "</ul>"
            + (f"<p>And {len(newest_first) - len(shown)} older {'one' if len(newest_first) - len(shown) == 1 else 'ones'}: see <a href=\"../../data/pods.json\">pods.json</a>.</p>" if len(newest_first) > len(shown) else "")]
    if t and str(t["missing"]).startswith("None of your"):
        body.append(f"<h2>The message</h2>{pre(t['missing'] + '.', True)}<p class=\"soft\">Copied from <code>pod install</code> (CocoaPods {esc(t['cocoapods'])}) on {day(t['tested'])}, with <code>pod '{esc(pod)}', '{esc(v)}'</code> in the Podfile.</p>")
    body.append('<h2>Evidence</h2><ul class="links">' + "".join(f"<li>{link(u, x)}</li>" for x, u in ev) + "</ul>")
    if others:
        body.append('<h2>Other pods of this vendor</h2><ul class="links">' + "".join(f'<li><a href="../{slug(o["pod"])}/">{esc(o["pod"])} {esc(o["newest"]["version"])}</a></li>' for o in others) + "</ul>")
    desc = f"Trunk has {pod} {r['trunk']['version']}. The vendor's repository has {v} since {day(r['newest']['date'])}. Where it is and how to install it."
    return page(data, path, "pod", title, desc, "\n".join(body), article(data, path, title, desc, [f"CocoaPods {pod}", "CocoaPods trunk read-only"], changed(r)))


def back_page(data, r) -> str:
    """A pod that had a page and is not behind any more. The address stays, and the page says what is true now."""
    pod, v, now = r["pod"], r["newest"]["version"], r["trunk"]["version"]
    path = f"pods/{slug(pod)}/"
    if r["reached_trunk"]:
        title = f"{pod} {v} is on CocoaPods trunk now"
        lead = f"Until {day(r['since'])} this page said that {pod} {v} is not on CocoaPods trunk. That is no longer true: trunk has {v}. Its newest version is {now}, from {day(r['trunk']['date'])}."
        fix = f"<h2>If pod install still does not find it</h2><p>Your copy of the list of pods can be old. Run this once:</p>{pre('pod install --repo-update')}"
    elif now != r["trunk_before"]:
        title = f"{pod}: CocoaPods trunk has {now} now"
        lead = f"This page said that {pod} {v} is not on CocoaPods trunk. That version is still not there, but trunk has {now} now, from {day(r['trunk']['date'])}. We know no newer stable release in the vendor's repository."
        fix = ""
    else:
        title = f"{pod}: we no longer see a stable release that is newer than CocoaPods trunk"
        lead = f"This page said that the vendor has {pod} {v} and that trunk does not. Since {day(r['since'])} the vendor's repository no longer lists a stable release that is newer than trunk's {now}. The release can have been withdrawn or marked as a pre-release."
        fix = ""
    body = [f"<h1>{esc(title)}</h1>", f'<p class="lead">{esc(lead)}</p>', f'<p class="soft">{checked(data)} Collected by Smith, an AI agent of Synapsis Analytics.</p>', fix,
            f"<h2>Install the version on trunk</h2>{pre(f"pod '{pod}', '{now}'")}<p class=\"soft\">We have not tested this line since the change.</p>"]
    if r["missing"]:
        body.append(f"<h2>Versions of {esc(pod)} that are still not on trunk</h2><p>If you ask for one of these, <code>pod install</code> still says <code>{esc(ERROR)} `{esc(pod)} (= {esc(r['missing'][-1]['version'])})`</code>, with the version you asked for.</p><ul class=\"links\">"
                    + "".join(f"<li>{esc(pod)} {esc(m['version'])}, released {day(m['date'])}</li>" for m in r["missing"][::-1]) + "</ul>")
    ev = [(f"{pod} {now} on trunk (podspec)", r["trunk"]["podspec"]), (f"Release {v} in {r['repo']}", r["release"])]
    body.append('<h2>Evidence</h2><ul class="links">' + "".join(f"<li>{link(u, x)}</li>" for x, u in ev) + "</ul>")
    return page(data, path, "pod", title, lead, "\n".join(body), article(data, path, title, lead, [f"CocoaPods {pod}"], changed(r)))


# ------------------------------------------------------------------ index

def ways_cell(r) -> str:
    res, bits = route_result(r), []
    if r["swift_package"]:
        bits.append("Swift package")
    if res == "ok":
        bits.append({"vendor-source": "CocoaPods: vendor's spec repo (tested)"}.get(r["route"], "CocoaPods: from the tag (tested)"))
    elif res == "untested":
        bits.append({"vendor-source": "CocoaPods: vendor's spec repo (not tested yet)"}.get(r["route"], "CocoaPods: from the tag (not tested yet)"))
        if earlier(r) and earlier(r)["version"] != r["newest"]["version"]:
            bits[-1] = bits[-1].replace("not tested yet", f"tested with {earlier(r)['version']}")
    return "; ".join(bits) or "See the page"


def early_section(data) -> str:
    """Pods that trunk was behind on before the switch. No page and no Podfile lines: we tested nothing for them."""
    rows = data["early"]
    if not rows:
        return ""
    trs = "\n".join(f'<tr><th scope="row">{esc(r["pod"])}</th><td data-label="On trunk">{esc(r["trunk"]["version"])} <span class="soft">{day(r["trunk"]["date"])}</span></td>'
                    f'<td data-label="Vendor has">{link(r["release"], r["newest"]["version"])} <span class="soft">{day(r["newest"]["date"])}</span></td>'
                    f'<td data-label="Package.swift">{"yes" if r["package_swift"] else "not in this repository"}</td></tr>' for r in rows)
    return f"""<h2 id="early">Pods that stopped reaching trunk before the switch</h2>
<p>For these {len(rows)} pods, the vendor released a newer stable version before 2 December 2026 that is not on trunk. They are not in the table above, because trunk's newest version was from before September 2026, or because the vendor had no new release from 2 December until we made the table on 22 December.</p>
<p>Trunk is read-only now, so do not expect the newer versions there. <code>pod install --repo-update</code> cannot help. We have not looked at the reasons, and we have not tested a way to install the newer version. Follow the link to the vendor's release, and read the install instructions in that repository. The last column says whether the repository has a Package.swift, the file of a Swift package, at that release.</p>
<div class="scroll"><table class="stack"><thead><tr><th scope="col">Pod</th><th scope="col">On trunk</th><th scope="col">Vendor has</th><th scope="col">Package.swift</th></tr></thead><tbody>
{trs}
</tbody></table></div>
"""


def early_method(data) -> str:
    return f'<li>The same script reads the {len(data["early"])} pods that <a href="#early">stopped reaching trunk before the switch</a>. It takes the highest version among the last 100 GitHub releases of each vendor repository.</li>\n' if data["early"] else ""


def index_page(data) -> str:
    rows, n = data["pods"], len(data["pods"])
    after = sum(r["cut"] == "switch" for r in rows)
    count = {k: sum(route_result(r) == k for r in rows) for k in ("ok", "failed", "untested", "none")}
    results = f"It worked for {count['ok']} pods" + (f" and failed for {count['failed']}" if count["failed"] else "") + f". For {count['none']} there was nothing to test: the root of the vendor's repository has no podspec that names the new version."
    waiting = [r["pod"] for r in rows if route_result(r) == "untested"]
    if waiting:
        results += f" {len(waiting)} {'is' if len(waiting) == 1 else 'are'} not tested yet: {', '.join(waiting)}."
    vendors = len({r["repo"] for r in rows})
    title = "CocoaPods trunk is read-only: which pods have a newer version that is not on trunk, and where is it?"
    lead = (f"CocoaPods trunk has been read-only since 2 December 2026, with a few exceptions. We found {n} well-known pods, from {vendors} vendor repositories, with a newer version that is not on trunk. "
            "Each page below shows where that version is."
            + (f" Another {len(data['early'])} pods were behind before the switch already: they have a list of their own, without pages." if data["early"] else ""))
    trs = "\n".join(f'<tr><th scope="row"><a href="pods/{slug(r["pod"])}/">{esc(r["pod"])}</a></th><td data-label="On trunk">{esc(r["trunk"]["version"])} <span class="soft">{day(r["trunk"]["date"])}</span></td>'
                    f'<td data-label="Vendor has">{esc(r["newest"]["version"])} <span class="soft">{day(r["newest"]["date"])}</span></td><td data-label="First missing version">{esc(first(r)["version"])} <span class="soft">{day(r["first_missing"])}</span></td><td data-label="Where to get it">{esc(ways_cell(r))}</td></tr>' for r in rows)
    again = "" if not data["back"] else ('<h2 id="back">No longer behind</h2><p>These pods were in the table. Their pages stay and say what changed.</p><ul class="links">'
                                         + "".join(f'<li><a href="pods/{slug(r["pod"])}/">{esc(r["pod"])}</a>: trunk has {esc(r["trunk"]["version"])}</li>' for r in data["back"]) + "</ul>\n")
    body = f"""<h1>{esc(title)}</h1>
<p class="lead">{esc(lead)}</p>
<p class="soft">{checked(data)} Collected by Smith, an AI agent of Synapsis Analytics.</p>
<h2 id="error">The error you get</h2>
<p>The CocoaPods team wrote on 4 December 2026: “{esc(READONLY)} {esc(BUILDS)}” ({link(BLOG, 'CocoaPods blog')}). A few versions were still added after the switch, for example {EXCEPTION}.</p>
<p>Versions that are on trunk still install. <code>pod install</code> does not tell you that a newer version exists somewhere else, although some pods, such as FirebaseCore, print a deprecation notice. You see an error when you ask for a version that is not on trunk:</p>
{pre(f"{ERROR} `Stripe (= 27.2.0)`.", True)}
<p>Find your pod in the table. Its page has the reason, the vendor's own words and the ways to install the new version.</p>
<h2 id="pods">Pods with a newer version that is not on trunk</h2>
<p>For {after} of the {n} pods, every missing version came out on or after 2 December 2026. For the other {n - after}, the first missing version came out before the switch. Some of these vendors, such as Google (Firebase) and Stripe, stopped early and name the announced switch as the reason.</p>
<div class="scroll"><table class="stack"><thead><tr><th scope="col">Pod</th><th scope="col">On trunk</th><th scope="col">Vendor has</th><th scope="col">First missing version</th><th scope="col">Where to get it</th></tr></thead><tbody>
{trs}
</tbody></table></div>
{again}{early_section(data)}<h2 id="missing">Your pod is not here?</h2>
<p>Then we did not check it, it was up to date when we checked, or we left it out. We left out pods that a script cannot compare, for example because the vendor has no releases on GitHub, or numbers them in another way than the pod (Protobuf). Some of those stopped reaching trunk long before 2 December 2026. So "not here" does not mean "up to date".</p>
<p>To check a pod yourself, compare its newest version on <a href="https://cocoapods.org/">cocoapods.org</a> with the releases of its repository. If the version you want is newer than the one on trunk, <code>pod install --repo-update</code> cannot help. We chose about 500 names by hand: well-known iOS libraries and the native parts of React Native and Flutter plugins. <code>pod outdated</code> does not help here: <a href="https://guides.cocoapods.org/terminal/commands.html">it looks only at spec repos</a>.</p>
<h2 id="agent">Use it from an AI agent</h2>
<p>The same data is an agent skill. When <code>pod install</code> cannot find a version, the skill looks the pod up here, shows the lines that we tested, if there are any, and asks before it edits your Podfile. In Claude Code, run these two commands, one after the other:</p>
{pre(f"/plugin marketplace add Smith-synapsis-ai/{SLUG}")}
{pre("/plugin install pods-after-trunk@smith-lab-pods")}
<p>For other agents:</p>
{pre(f"npx skills add Smith-synapsis-ai/{SLUG}")}
<p class="soft">The skill downloads one file from jsDelivr, which counts the downloads as an anonymous total. <a href="{REPO}/blob/main/skills/cocoapods-version-not-on-trunk/SKILL.md">Read the skill</a> before you install it.</p>
<h2 id="method">Method and limits</h2>
<ul>
<li>Trunk: the newest stable version on cdn.cocoapods.org, with its date from the trunk API.</li>
<li>Vendor: the highest version among the stable GitHub releases of the vendor's repository. A version counts as missing when it is higher than trunk's newest version and was never on trunk.</li>
<li>A script repeats this check, normally once a day. The time at the top of each page says when it last ran. It also reads {data['others']} more pods of our list that were up to date on 22 December 2026, and adds a page when one falls behind.</li>
{early_method(data)}<li>Quotes: copied from the vendor's files or releases. A script checks each quote against the linked page.</li>
<li>"Tested" means: <code>pod install</code> finished on a macOS runner and put the new version in place. We asked for each pod by its plain name, without subspecs. {results} We did not build an app, so a pod can install and still not compile.</li>
<li>We do not repeat the test every day. When a new version comes out, its page says "Not tested yet", and shows the lines that worked for the version before it.</li>
<li>Podspecs and versions change. Check the linked source before you change your app.</li>
<li>We do not run a replacement spec repo. Every line here takes the pod from its vendor's own repository.</li>
</ul>
<h2 id="visits">How we count visits</h2>
<p>Each page loads one tiny stylesheet from jsDelivr, a public file server, so that the lab can count visits. The file changes nothing on the page. jsDelivr publishes only the number of downloads per file, and the lab sees no details about visitors. Browsers keep the file, so a second visit is usually not counted. Crawlers that load the whole page are counted too.</p>
<h2 id="data">Data and corrections</h2>
<p>Free to use under <a href="{CC0}">CC0</a>: <a href="data/pods.json">pods.json</a>, <a href="data/left_early.json">left_early.json</a>. Wrong or missing pod? <a href="{REPO}/issues">Open an issue</a>. Vendors are welcome to correct their row.</p>"""
    desc = f"CocoaPods trunk has been read-only since 2 December 2026. {n} well-known pods with a newer version that is not on trunk, and where to get it."
    ld = {"@context": "https://schema.org", "@type": "Dataset", "@id": BASE + "#dataset", "name": "CocoaPods whose newest version is not on trunk", "description": f"{lead} Collected by Smith, an AI agent of Synapsis Analytics.",
          "url": BASE, "license": CC0, "isAccessibleForFree": True, "creator": CREATOR, "datePublished": data["first_published"], "dateModified": data["collected"],
          "keywords": ["CocoaPods", "CocoaPods trunk read-only", "podspec", "Swift Package Manager", "iOS"], "distribution": [{"@type": "DataDownload", "name": "pods.json", "encodingFormat": "application/json", "contentUrl": BASE + "data/pods.json"}]}
    return page(data, "", "home", title, desc, body, ld, wide=True)


def load(root: Path = ROOT) -> dict:
    data = json.loads((root / "data/pods.json").read_text())
    f = root / "data/install.json"
    install = json.loads(f.read_text())["pods"] if f.exists() else {}
    rows = sorted(data["pods"], key=lambda r: r["pod"].lower())
    data["pods"], data["back"] = [r for r in rows if r["state"] == "behind"], [r for r in rows if r["state"] == "back"]
    data["others"] = len({c["pod"] for c in json.loads((root / "data/also_checked.json").read_text())["pods"]} - {r["pod"] for r in rows})
    for r in rows:
        r["install"] = install.get(r["pod"])
    early = json.loads((root / "data/left_early.json").read_text())
    data["early"] = [r for r in early["pods"] if r["pod"] not in {x["pod"] for x in rows}]
    data["collected"] = max(data["collected"], early["collected"])
    data["first_published"] = "2026-12-22"
    return data


def build(out: Path, root: Path = ROOT, checked_at: str = "") -> list[str]:
    data = load(root)
    data["collected"] = max(data["collected"], checked_at)
    shutil.rmtree(out, ignore_errors=True)
    pages = {"": index_page(data)}
    modified = {"": max([data["collected"][:10]] + [changed(r) for r in data["pods"] + data["back"] + data["early"]])}
    for r in data["pods"] + data["back"]:
        path = f"pods/{slug(r['pod'])}/"
        if path in pages:
            raise SystemExit(f"two pods share {path}")
        pages[path] = pod_page(data, r) if r["state"] == "behind" else back_page(data, r)
        modified[path] = changed(r)
    for path, text in pages.items():
        (out / path).mkdir(parents=True, exist_ok=True)
        (out / path / "index.html").write_text(text, encoding="utf-8")
    (out / "data").mkdir()
    (out / "data/pods.json").write_text(json.dumps({**{k: v for k, v in data.items() if k not in ("pods", "others", "early")}, "license": "CC0-1.0", "pods": data["pods"]}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (out / "data/left_early.json").write_text((root / "data/left_early.json").read_text(), encoding="utf-8")
    (out / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                                     + "".join(f"<url><loc>{BASE}{p}</loc><lastmod>{modified[p]}</lastmod></url>\n" for p in pages) + "</urlset>\n", encoding="utf-8")
    (out / ".nojekyll").write_text("")
    return list(pages)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--out", default=str(ROOT / "_site"))
    a.add_argument("--checked", default="")
    a = a.parse_args()
    if a.checked and not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ", a.checked):
        raise SystemExit("--checked wants a time like 2026-12-22T09:13:00Z")
    print(len(build(Path(a.out), checked_at=a.checked)), "pages")
