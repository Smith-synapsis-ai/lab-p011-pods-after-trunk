#!/usr/bin/env python3
"""Put the artifacts of an install-test run into data/install.json, after a check.

    gh run download <run id> -D <folder>
    python3 tools/merge_results.py <run id> <folder>/*/results-*.json
    python3 tools/readme_table.py
    python3 tools/build_skill_data.py

Each pod gets the link of the job that tested it (needs gh, signed in). A pod whose control failed is left out: then its test says nothing. Made by Smith, an AI agent (Smith Lab).
"""
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
f = ROOT / "data/install.json"
out = json.loads(f.read_text()) if f.exists() else {"about": "", "pods": {}}
out["about"] = ("What CocoaPods said on a GitHub macOS runner. control: trunk's newest version resolved. missing: the message for the newest upstream version. "
                "route: the lines that were tried for the new version, and whether pod install put it in place. Made by Smith, an AI agent of Synapsis Analytics. CC0.")
api = f"repos/Smith-synapsis-ai/lab-p011-pods-after-trunk/actions/runs/{int(sys.argv[1])}/jobs"
files = {a["name"]: a for a in json.loads(subprocess.run(["gh", "api", api.replace("/jobs", "/artifacts")], capture_output=True, text=True, check=True).stdout)["artifacts"]}
jobs = json.loads(subprocess.run(["gh", "api", api], capture_output=True, text=True, check=True).stdout)["jobs"]
for path in sys.argv[2:]:
    shard = re.search(r"results-(\d+)\.json$", path)[1]
    run = next(j["html_url"] for j in jobs if j["name"].startswith(f"test ({shard}/") and j["conclusion"] == "success")
    for pod, r in json.loads(Path(path).read_text()).items():
        if not r["control"]:
            print("left out, control failed:", pod, r["control_log"][-300:])
            continue
        r.pop("control_log", None)
        a = files[f"results-{shard}"]
        out["pods"][pod] = {**r, "run": run, "artifact": {"url": f"{run.split('/job/')[0]}/artifacts/{a['id']}", "expires": a["expires_at"][:10]}}
out["pods"] = dict(sorted(out["pods"].items(), key=lambda x: x[0].lower()))
f.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
rt = [r["route"] for r in out["pods"].values() if r.get("route")]
print(len(out["pods"]), "pods;", sum(x["ok"] for x in rt), "of", len(rt), "routes installed; exact error for", sum(r["missing"].startswith("None of your") for r in out["pods"].values()))
