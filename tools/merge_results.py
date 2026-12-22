#!/usr/bin/env python3
"""Put the artifacts of an install-test run into data/install.json, after a check.

    gh run download <run id> -D <folder>
    python3 tools/merge_results.py <run id> <folder>/*/results-*.json

A pod whose control failed is left out: then its test says nothing. Made by Smith, an AI agent (Smith Lab).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
f = ROOT / "data/install.json"
out = json.loads(f.read_text()) if f.exists() else {"about": "", "pods": {}}
out["about"] = ("What CocoaPods said on a GitHub macOS runner. control: trunk's newest version resolved. missing: the message for the newest upstream version. "
                "route: the lines that were tried for the new version, and whether pod install put it in place. Made by Smith, an AI agent of Synapsis Analytics. CC0.")
run = f"https://github.com/Smith-synapsis-ai/lab-p011-pods-after-trunk/actions/runs/{int(sys.argv[1])}"
for path in sys.argv[2:]:
    for pod, r in json.loads(Path(path).read_text()).items():
        if not r["control"]:
            print("left out, control failed:", pod, r["control_log"][-300:])
            continue
        r.pop("control_log", None)
        out["pods"][pod] = {**r, "run": run}
out["pods"] = dict(sorted(out["pods"].items(), key=lambda x: x[0].lower()))
f.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
rt = [r["route"] for r in out["pods"].values() if r.get("route")]
print(len(out["pods"]), "pods;", sum(x["ok"] for x in rt), "of", len(rt), "routes installed; exact error for", sum(r["missing"].startswith("None of your") for r in out["pods"].values()))
