"""Check 1 (no API calls): search effort per model: search calls per run and the k used, for all runs and for the never-retrieved pairs only.

Output: results/scored_v2/post_freeze_checks/search_effort/ (search_effort.md, per_run.csv, summary.csv).

Sources (read only): the run files results/scored_v2/<model>_<shop>.csv (column `searches` = search calls of the run, `tool_calls` = all tool calls), `final_judged.csv` (which runs are on pairs where the shop sells the type),
the agent traces `harness/traces/<run_id>.jsonl` (the `k` of each search call; cross-checked against `section_c_replay_searches.csv`, 3,723 searches of the 960 Qwen and GPT-5.5 draw 0 runs, ERRATA item 6), and the never-retrieved pairs of the corrected section c (round-3 stage,
`round3_sensitivity.search_vs_choice` on the replayed seen sets, as in finding 4 of the evidence pack): Qwen 42 pairs, GPT-5.5 draw 0 11 pairs.
Population: runs on the 407 pairs where the shop sells the type (the population of report.md): Qwen 407, GPT-5.5 draw 0 407, draw 1 42, draw 2 42.
Quartiles: numpy default (linear interpolation). k = the number of results the agent asked for in one search call (1-10; the tool clips to 10; the agent's default is 10).
"""
from __future__ import annotations

import csv
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
sys.path.insert(0, str(ROOT))
import evidence_pack as EP                                        # noqa: E402  (loads the evidence data; no API calls)

OUT = ROOT / "results" / "scored_v2"
DEST = OUT / "post_freeze_checks" / "search_effort"
DEST.mkdir(parents=True, exist_ok=True)
SHOPS = ("bagnodistile", "deghi", "dwelli", "ikea", "inbagno", "iperceramica", "jobagno", "obi")
LABEL = {"qwen": "Qwen2.5-32B", "gpt_d0": "GPT-5.5 draw 0", "gpt_d1": "GPT-5.5 draw 1", "gpt_d2": "GPT-5.5 draw 2"}


def rd(p):
    return list(csv.DictReader(Path(p).open(encoding="utf-8", newline="")))


def q(v, p):
    return float(np.percentile(v, p)) if v else float("nan")


def stats(v):
    return {"n": len(v), "min": min(v), "q1": q(v, 25), "median": q(v, 50), "q3": q(v, 75), "max": max(v), "mean": statistics.fmean(v)}


def main():
    F = rd(OUT / "final_judged.csv")
    pop = {(r["model"], r["retailer"], r["intent_id"]) for r in F if r["shop_sells_type"] == "y"}
    runs = {}                                           # (model, retailer, intent) -> row of the run file
    for m in LABEL:
        for s in SHOPS:
            p = OUT / f"{m}_{s}.csv"
            if p.exists():
                for r in rd(p):
                    runs[(m, r["retailer"], r["intent_id"])] = r
    assert pop <= set(runs), "a judged run has no run row"
    ks = defaultdict(list)                              # run_id -> [k per search call], from the trace (draws 1 and 2 are not in the replay file)
    import json
    for k in pop:
        rid = runs[k]["run_id"]
        for l in (ROOT / "harness" / "traces" / f"{rid}.jsonl").read_text(encoding="utf-8").splitlines():
            e = json.loads(l)
            if e.get("event") == "tool_result" and e.get("name") == "search":
                a = e.get("arguments") or {}
                ks[rid].append(max(1, min(int(a.get("k") or 10), 10)))
        ks.setdefault(rid, [])
    rep = defaultdict(list)                             # the same from the replay file (Qwen and GPT-5.5 draw 0), as a cross-check
    for r in rd(OUT / "section_c_replay_searches.csv"):
        rep[r["run_id"]].append((int(r["n"]), int(r["k"])))
    xcheck = sum(1 for k in pop if k[0] in ("qwen", "gpt_d0") and [x for _, x in sorted(rep[runs[k]["run_id"]])] != ks[runs[k]["run_id"]])
    # consistency: the replay file lists every search of the run files
    
    bad = [k for k in pop if len(ks[runs[k]["run_id"]]) != int(runs[k]["searches"])]
    # never-retrieved pairs
    rows = EP.qwen_never()
    nev = {m: {(x["retailer"], x["intent_id"]) for x in rows if x["model"] == m and x["class"] == "never_retrieved"} for m in ("qwen", "gpt_d0")}
    assert len(nev["qwen"]) == 42 and len(nev["gpt_d0"]) == 11, (len(nev["qwen"]), len(nev["gpt_d0"]))
    groups = []                                         # (label, model, [keys])
    for m in LABEL:
        keys = sorted(k for k in pop if k[0] == m)
        groups.append((f"{LABEL[m]}: all runs", m, keys))
    for m in ("qwen", "gpt_d0"):
        inn = sorted(k for k in pop if k[0] == m and (k[1], k[2]) in nev[m])
        out = sorted(k for k in pop if k[0] == m and (k[1], k[2]) not in nev[m])
        groups += [(f"{LABEL[m]}: never-retrieved pairs only", m, inn), (f"{LABEL[m]}: all other runs (comparison)", m, out)]
    per_run = []
    summ = []
    md = ["# Check 1: search effort per model\n",
          "No API calls. Script `analysis/check_search_effort.py`. Population: runs on the 407 pairs where the shop sells the type (Qwen 407, GPT-5.5 draw 0 407, draws 1 and 2: 42 each). "
          "A *search call* is one `search` tool call of the run (the run file's `searches`); *k* is the number of results the agent asked for in that call. "
          "Never-retrieved pairs: the corrected section c, round-3 stage (Qwen 42 pairs, GPT-5.5 draw 0: 11 pairs); for the GPT-5.5 draws 1 and 2 no never-retrieved set is defined, so they are shown for all runs only.\n",
          f"Source of k: the `search` calls of each run's trace (`harness/traces/<run_id>.jsonl`, argument `k`, default 10, clipped to 1-10 as the tool does). Consistency checks: the number of search calls read from the traces equals the run file's `searches` for all but {len(bad)} of the {len(pop)} runs; "
          f"the k sequence equals the one in `section_c_replay_searches.csv` for all but {xcheck} of the Qwen and GPT-5.5 draw 0 runs.\n",
          "## Search calls per run\n",
          "| group | runs | min | Q1 | median | Q3 | max | mean | runs with exactly 1 search | runs with 0 searches |", "|---|---|---|---|---|---|---|---|---|---|"]
    kmd = ["", "## k used per search call\n",
           "| group | search calls | min | Q1 | median | Q3 | max | share k = 10 | share k = 5 | share k <= 5 | runs whose every search used k <= 5 |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    dist = ["", "## Distribution of search calls per run (number of runs with 1, 2, 3, ... searches)\n"]
    for label, m, keys in groups:
        n_s = [int(runs[k]["searches"]) for k in keys]
        allk = [x for k in keys for x in ks.get(runs[k]["run_id"], [])]
        if not keys:
            continue
        s = stats(n_s)
        one = sum(1 for x in n_s if x == 1)
        zero = sum(1 for x in n_s if x == 0)
        md.append(f"| {label} | {s['n']} | {s['min']} | {s['q1']:.1f} | {s['median']:.1f} | {s['q3']:.1f} | {s['max']} | {s['mean']:.2f} | {one} ({100 * one / len(n_s):.0f}%) | {zero} |")
        sk = stats(allk)
        k10 = sum(1 for x in allk if x == 10)
        k5 = sum(1 for x in allk if x == 5)
        k5m = sum(1 for x in allk if x <= 5)
        lowrun = sum(1 for k in keys if ks.get(runs[k]["run_id"]) and max(ks[runs[k]["run_id"]]) <= 5)
        kmd.append(f"| {label} | {sk['n']} | {sk['min']} | {sk['q1']:.1f} | {sk['median']:.1f} | {sk['q3']:.1f} | {sk['max']} | {k10} ({100 * k10 / len(allk):.0f}%) | {k5} ({100 * k5 / len(allk):.0f}%) | {k5m} ({100 * k5m / len(allk):.0f}%) | {lowrun} of {len(keys)} |")
        c = Counter(n_s)
        dist.append(f"- {label}: " + ", ".join(f"{n} search{'es' if n != 1 else ''}: {c[n]}" for n in sorted(c)))
        ck = Counter(allk)
        dist.append(f"  - k values (search calls): " + ", ".join(f"k={x}: {ck[x]}" for x in sorted(ck)))
        summ.append({"group": label, "runs": s["n"], "searches_min": s["min"], "searches_q1": s["q1"], "searches_median": s["median"], "searches_q3": s["q3"], "searches_max": s["max"], "searches_mean": round(s["mean"], 3),
                     "runs_with_exactly_1_search": one, "share_exactly_1": round(one / len(n_s), 4), "search_calls": sk["n"], "k_min": sk["min"], "k_q1": sk["q1"], "k_median": sk["median"], "k_q3": sk["q3"], "k_max": sk["max"],
                     "share_k10": round(k10 / len(allk), 4), "share_k5": round(k5 / len(allk), 4)})
        for k in keys:
            per_run.append({"group": label, "model": m, "retailer": k[1], "intent_id": k[2], "run_id": runs[k]["run_id"], "searches": runs[k]["searches"], "tool_calls": runs[k]["tool_calls"],
                            "ks": ";".join(map(str, ks.get(runs[k]["run_id"], [])))})
    with (DEST / "summary.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(summ[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(summ)
    with (DEST / "per_run.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(per_run[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(per_run)
    notes = ["", "## Reading\n",
             "- Quartiles are of integer counts and use linear interpolation, so a quartile can fall between two integers. The distributions above are given in full so they can be read directly.",
             "- The never-retrieved rows are a subset of pairs defined by the outcome (no fitting product in the agent's results), so a short search effort is part of what puts a pair there; the comparison row shows the model's other runs. No cause is claimed from this table.",
             "- The tool budget is 12 calls per run (searches and product openings together), which caps the number of searches at 12; the agents asked for k = 5 or k = 10 only (no other value occurs).",
             "- `tool_calls` (searches + product openings) is in `per_run.csv` next to the search count."]
    (DEST / "search_effort.md").write_text("\n".join(md + kmd + dist + notes) + "\n", encoding="utf-8")
    print("\n".join(md + kmd + dist))


if __name__ == "__main__":
    main()
