"""Write results/scored_v2/FROZEN_ADDENDUM.txt: the agent traces are not listed in FROZEN.txt (which stays unchanged), so their aggregate digests and the git tag are recorded here.

    python analysis/freeze_addendum.py            # write
    python analysis/freeze_addendum.py --check    # verify the traces against the addendum and the tag

Aggregate recipe (same as the catalogue records in FROZEN.txt): sha256 over the lines "<file name> <sha256 of the file>\\n" in sorted file-name order.
No model calls.
"""
from __future__ import annotations

import csv
import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "scored_v2"
TRACES = ROOT / "harness" / "traces"
ADDENDUM = OUT / "FROZEN_ADDENDUM.txt"
SHOPS = ["ikea", "deghi", "inbagno", "obi", "iperceramica", "dwelli", "jobagno", "bagnodistile"]


def aggregate(paths: list) -> str:
    h = hashlib.sha256()
    for p in sorted(paths, key=lambda x: x.name):
        h.update(f"{p.name} {hashlib.sha256(p.read_bytes()).hexdigest()}\n".encode())
    return h.hexdigest()


def run_traces() -> list:
    ids = []
    for m in ("qwen", "gpt_d0"):
        for s in SHOPS:
            ids += [r["run_id"] for r in csv.DictReader((OUT / f"{m}_{s}.csv").open(encoding="utf-8", newline=""))]
    return [TRACES / f"{i}.jsonl" for i in ids]


def git(*a) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def values() -> dict:
    used = run_traces()
    allf = sorted(TRACES.glob("*.jsonl"))
    return {"tag": "scored_v2_final", "tag_commit": git("rev-parse", "scored_v2_final^{commit}"), "used_n": len(used), "used": aggregate(used), "all_n": len(allf), "all": aggregate(allf)}


def main() -> None:
    v = values()
    if "--check" in sys.argv:
        old = dict(l.split("=", 1) for l in ADDENDUM.read_text(encoding="utf-8").splitlines() if "=" in l and not l.startswith("#"))
        bad = [k for k in ("used", "all") if old.get(k) != v[k]]
        diff = git("diff", "--name-only", "scored_v2_final", "--", "harness/traces")
        print("traces match the addendum" if not bad else f"traces differ from the addendum: {bad}", "| vs tag:", "identical" if not diff else "DIFFERS")
        sys.exit(1 if bad or diff else 0)
    lines = ["# FROZEN_ADDENDUM: the agent traces are not listed in FROZEN.txt (unchanged). Recorded here, written by analysis/freeze_addendum.py (no model calls).",
             "# aggregate = sha256 over the lines '<trace file name> <sha256 of the file>' in sorted file-name order (same recipe as the catalogue records in FROZEN.txt).",
             "# the traces are tracked in git; at the tag below they are identical to these digests (verify: python analysis/freeze_addendum.py --check).",
             f"tag={v['tag']}", f"tag_commit={v['tag_commit']}",
             f"used_traces_n={v['used_n']}  # the 960 traces of the Qwen and GPT-5.5 draw 0 runs (run_id column of the 16 run files)", f"used={v['used']}",
             f"all_traces_n={v['all_n']}  # every file in harness/traces (includes the 2 extra GPT-5.5 draws, the pilot and the earlier runs)", f"all={v['all']}"]
    ADDENDUM.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"-> {ADDENDUM}")


if __name__ == "__main__":
    main()
