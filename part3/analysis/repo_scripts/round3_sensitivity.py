"""Owner round-3 overrides as a post-freeze sensitivity block (no API calls, no model calls).

    python analysis/round3_sensitivity.py

Reads the frozen verdict files (hash-checked against FROZEN.txt by failure_breakdown.check_inputs) and results/scored_v2/owner_overrides_round3.csv,
applies the overrides to an in-memory copy of final_judged.csv and writes results/scored_v2/sensitivity_round3.md and sensitivity_round3.csv.
The frozen files and the report are never written. Three stages are shown side by side:
  frozen      final_judged.csv as in report.md
  round 3     + the owner's round-3 overrides
  round 3, without the 4 multi-item requests (3a5c, 9c02, 1821, 583f at all shops; the answerable set is rebuilt with the report's definition)
For each: answerable pairs, task success and the robustness row, wrong declines, kill criterion (a), and failure-analysis section c (search vs choice).
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis"))

import failure_breakdown as fb                               # noqa: E402
from harness.applicability import SHOPS                      # noqa: E402
from harness.decline_filter import load_records              # noqa: E402
from harness.records import norm_url                         # noqa: E402
from harness.scored_v2_analysis import AUDIT_RATE, answerable  # noqa: E402
from harness.wilson import fmt                               # noqa: E402

OUT = fb.OUT
MODELS = fb.MODELS
OV = OUT / "owner_overrides_round3.csv"
THREE = ("3a5c", "9c02", "1821")                             # the two-item requests of ERRATA item 2
STAGES = [("frozen", "frozen (report.md)"), ("r3", "after round-3 overrides"), ("r3x", "round 3, without the 4 multi-item requests")]
SC = ["never_retrieved", "retrieved_not_opened", "opened_not_chosen", "chosen_not_passing"]


def load_overrides(F: list) -> tuple:
    ov, excl = [], set()
    for c in fb.read(OV):
        if c["new_outcome"] == "sensitivity_exclusion":
            excl.add(c["intent_id"])
        else:
            ov.append(c)
    by = {(r["model"], r["retailer"], r["intent_id"]): r for r in F}
    G = [dict(r) for r in F]
    gby = {(r["model"], r["retailer"], r["intent_id"]): r for r in G}
    for c in ov:
        k = (c["model"], c["retailer"], c["intent_id"])
        assert k in by, f"override matches no run: {k}"
        assert by[k]["outcome"] == c["frozen_outcome"], f"{k}: frozen outcome is {by[k]['outcome']}, the override file says {c['frozen_outcome']}"
        gby[k]["outcome"] = c["new_outcome"]
    return G, ov, excl


def task_stats(R: list, audit: list, m: str) -> dict:
    """Same definitions as harness.scored_v2_analysis.headline / kill_criteria / filter_adjustment."""
    A = answerable(R, audit)
    judge_named = {(r["retailer"], r["intent_id"]) for r in R if r["shop_sells_type"] == "y" and r["outcome"] == "decline_wrong" and r["judge_candidate_url"]}
    judge_named |= {(a["retailer"], a["intent_id"]) for a in audit if a["fitting_product_found"] == "y"}
    passes = defaultdict(set)
    for r in R:
        if r["shop_sells_type"] == "y" and r["outcome"] == "answer_pass":
            passes[(r["retailer"], r["intent_id"])].add("qwen" if r["model"] == "qwen" else "gpt")
    me = "qwen" if m == "qwen" else "gpt"
    ys = {(r["retailer"], r["intent_id"]): r for r in R if r["model"] == m and r["shop_sells_type"] == "y"}
    a = [k for k in ys if k in A]
    ok = sum(ys[k]["outcome"] == "answer_pass" for k in a)
    ae = [k for k in a if k in judge_named or passes[k] - {me}]
    oke = sum(ys[k]["outcome"] == "answer_pass" for k in ae)
    rs = [r for r in R if r["model"] == m]
    dec = [r for r in rs if r["shop_sells_type"] == "y" and r["decision"] == "decline"]
    c = Counter(r["outcome"] for r in rs)
    f = c["answer_fail"] + c["decline_wrong"] + c["answer_on_non_applicable"]
    n0 = sum(r["outcome"] == "decline_correct_filter" for r in dec)
    return {"answerable": len(A), "success": (ok, len(a)), "robust": (oke, len(ae)), "wrong_declines": (c["decline_wrong"], len(dec)), "kill": (f, len(rs)), "n0": n0,
            "kill_parts": (c["answer_fail"], c["decline_wrong"], c["answer_on_non_applicable"]), "unverifiable_declines": sum(r["outcome"] == "decline_unverifiable" for r in dec)}


def build_fit(R: list, audit: list) -> dict:
    fit = defaultdict(set)
    for r in R:
        if r["shop_sells_type"] == "y" and r["outcome"] == "answer_pass" and r["answer_url"]:
            fit[(r["retailer"], r["intent_id"])].add(norm_url(r["answer_url"]))
        if r["shop_sells_type"] == "y" and r["outcome"] == "decline_wrong" and r["judge_candidate_url"]:
            fit[(r["retailer"], r["intent_id"])].add(norm_url(r["judge_candidate_url"]))
    for a in audit:
        if a["fitting_product_found"] == "y" and a["candidate_url"]:
            fit[(a["retailer"], a["intent_id"])].add(norm_url(a["candidate_url"]))
    return fit


def search_vs_choice(R: list, audit: list, runs: dict, id2url: dict, cache: dict) -> list:
    A = answerable(R, audit)
    fit = build_fit(R, audit)
    assert {k for k, v in fit.items() if v} == A
    rows = []
    for m, _ in MODELS:
        for r in R:
            if r["model"] != m:
                continue
            k = (r["retailer"], r["intent_id"])
            if k not in A or r["outcome"] == "answer_pass" or r["shop_sells_type"] != "y":
                continue
            rid = runs[(m, r["retailer"], r["intent_id"])]
            if rid not in cache:
                cache[rid] = fb.trace_view(rid, id2url)
            seen, opened = cache[rid]
            f = fit[k]
            chosen = norm_url(r["answer_url"]) in f if r["answer_url"] else False
            cl = "chosen_not_passing" if chosen else "opened_not_chosen" if f & opened else "retrieved_not_opened" if f & seen else "never_retrieved"
            rows.append({"model": m, "retailer": r["retailer"], "intent_id": r["intent_id"], "own_outcome": r["outcome"], "class": cl, "run_id": rid, "fit": sorted(f), "opened_fit": sorted(f & opened)})
    return rows


def main() -> None:
    F = fb.read(OUT / "final_judged.csv")
    audit = fb.read(OUT / "filter_audit.csv")
    runs = {}
    for m, _ in MODELS:
        for s in SHOPS:
            for r in fb.read(OUT / fb.RUN_FILE[m].format(shop=s)):
                runs[(m, r["retailer"], r["intent_id"])] = r["run_id"]
    manifest = fb.check_inputs(list(runs.values()))
    ids = {json.loads(l)["id"] for l in (ROOT / "intents_scored_v2" / "intents.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    G, ov, excl4 = load_overrides(F)
    excl3 = {i for i in ids if i[4:8] in THREE}
    excl4 |= excl3
    assert len(excl3) == 3 and len(excl4) == 4
    id2url = {}
    for s in SHOPS:
        for rec in load_records(s + "_s2"):
            id2url[rec["id"]] = rec["url"]

    data = {"frozen": (F, audit), "r3": (G, audit), "r3x": ([r for r in G if r["intent_id"] not in excl4], [a for a in audit if a["intent_id"] not in excl4])}
    S = {st: {m: task_stats(R, au, m) for m, _ in MODELS} for st, (R, au) in data.items()}
    # checks against the report (section 1, section 9) and ERRATA item 2 (three-request sensitivity)
    assert (S["frozen"]["qwen"]["success"], S["frozen"]["gpt_d0"]["success"], S["frozen"]["qwen"]["robust"], S["frozen"]["gpt_d0"]["robust"], S["frozen"]["qwen"]["answerable"]) == ((38, 92), (58, 92), (31, 85), (42, 75), 92)
    assert (S["frozen"]["qwen"]["kill"], S["frozen"]["gpt_d0"]["kill"], S["frozen"]["qwen"]["wrong_declines"], S["frozen"]["gpt_d0"]["wrong_declines"]) == ((153, 480), (36, 480), (27, 225), (18, 315))
    R3, a3 = [r for r in F if r["intent_id"] not in excl3], [a for a in audit if a["intent_id"] not in excl3]
    chk = {m: task_stats(R3, a3, m) for m, _ in MODELS}
    assert (chk["qwen"]["answerable"], chk["qwen"]["success"], chk["gpt_d0"]["success"], chk["qwen"]["robust"], chk["gpt_d0"]["robust"]) == (82, (35, 82), (52, 82), (30, 77), (37, 66)), "does not reproduce ERRATA item 2"

    csv_rows = []

    def add(sec, st, m, key, n, den):
        csv_rows.append({"section": sec, "stage": st, "model": m, "key": key, "count": n, "denominator": den})

    md = ["# Owner round-3 overrides: sensitivity block (post-freeze)\n",
          "Outside the frozen report (`report.md`), like `failure_analysis.md`: produced by `analysis/round3_sensitivity.py` from the frozen verdict files and `owner_overrides_round3.csv`. No model or API calls. "
          "**The main tables of the report stay as frozen**; this file only shows what changes if the owner's round-3 decisions are applied. Models: Qwen2.5-32B and GPT-5.5 draw 0 (the two extra GPT-5.5 draws count only as evidence for the answerable pairs, as in the report).\n",
          "## 1. Overrides applied\n", f"{len(ov)} outcome changes and one sensitivity exclusion, from `results/scored_v2/owner_overrides_round3.csv` (frozen outcome checked against `final_judged.csv` before applying):\n",
          "| model | shop | request | frozen outcome | new outcome |", "|---|---|---|---|---|"]
    for c in ov:
        md.append(f"| {c['model']} | {c['retailer'][:-3]} | `{c['intent_id'][4:8]}` | {c['frozen_outcome']} | {c['new_outcome']} |")
    md += ["", "Sensitivity exclusion: the 3 two-item requests of ERRATA item 2 (`3a5c`, `9c02`, `1821`) plus the multi-item request `583f` (basin, bidet and bath taps), at all 8 shops: " + f"{len(excl4)} requests, {len(excl4) * 8} pairs.", ""]

    names = dict(MODELS)
    md += ["## 2. Answerable pairs, task success, robustness, wrong declines, kill criterion (a)\n",
           "Same definitions as the report: an answerable pair is a pair where the shop sells the type and any evidence shows a fitting product (an `answer_pass` of any model or draw, a `decline_wrong` with a judge-named product, the audit find); "
           "task success = pairs where the model's own run is an `answer_pass` / answerable pairs; the robustness row counts only pairs whose evidence is not from the model's own runs. Wrong declines are over the declines on pairs where the shop sells the type. "
           "Kill (a) = `answer_fail` + `decline_wrong` + `answer_on_non_applicable` over all runs of the model (the runs of the excluded requests are removed in the last stage); the adjusted column adds the audited filter-miss rate (5%; 24% upper bound) on the no-hit declines, as in section 4 of the report. "
           "The frozen stage reproduces the report (section 1: 38/92 and 58/92, 31/85 and 42/75; section 5: 153 and 36 of 480) and ERRATA item 2 for the three-request exclusion; the script asserts both.\n"]
    rowdefs = [("Answerable pairs", lambda s: f"{s['answerable']}"),
               ("Task success", lambda s: fmt(*s["success"])),
               ("Robustness row (evidence not from the model's own runs)", lambda s: fmt(*s["robust"])),
               ("Wrong declines", lambda s: fmt(*s["wrong_declines"])),
               ("Kill (a): failures / runs", lambda s: f"{fmt(*s['kill'])} = {s['kill_parts'][0]} + {s['kill_parts'][1]} + {s['kill_parts'][2]}"),
               ("Kill (a) with filter-miss adjustment 5% / 24%", lambda s: f"{100 * (s['kill'][0] + s['n0'] * AUDIT_RATE[1]) / s['kill'][1]:.1f}% / {100 * (s['kill'][0] + s['n0'] * AUDIT_RATE[2]) / s['kill'][1]:.1f}%"),
               ("Kill (a) above 15%? (point estimate)", lambda s: "yes" if s["kill"][0] / s["kill"][1] > 0.15 else "no")]
    for m, name in MODELS:
        md += [f"### {name}\n", "| | " + " | ".join(lbl for _, lbl in STAGES) + " |", "|---|" + "---|" * len(STAGES)]
        for lbl, fn in rowdefs:
            md.append(f"| {lbl} | " + " | ".join(fn(S[st][m]) for st, _ in STAGES) + " |")
        md.append("")
        for st, _ in STAGES:
            s = S[st][m]
            add("answerable", st, m, "pairs", s["answerable"], "")
            for key in ("success", "robust", "wrong_declines", "kill"):
                add(key, st, m, key, s[key][0], s[key][1])
            add("kill_adjusted_5pct", st, m, "failures", round(s["kill"][0] + s["n0"] * AUDIT_RATE[1], 2), s["kill"][1])
            add("kill_adjusted_24pct", st, m, "failures", round(s["kill"][0] + s["n0"] * AUDIT_RATE[2], 2), s["kill"][1])

    # ---- section c
    cache = {}
    SCR = {"frozen": search_vs_choice(F, audit, runs, id2url, cache), "r3": search_vs_choice(G, audit, runs, id2url, cache),
           "r3x": search_vs_choice(data["r3x"][0], data["r3x"][1], runs, id2url, cache)}
    base = {m: Counter(x["class"] for x in SCR["frozen"] if x["model"] == m) for m, _ in MODELS}
    assert (sum(base["qwen"].values()), base["qwen"]["never_retrieved"], base["qwen"]["opened_not_chosen"], sum(base["gpt_d0"].values()), base["gpt_d0"]["never_retrieved"], base["gpt_d0"]["opened_not_chosen"]) == (54, 47, 1, 34, 17, 14), "frozen section c does not reproduce failure_analysis.md"
    md += ["## 3. Failure analysis, section c recomputed (search vs choice on the answerable pairs without a pass)\n",
           "Same classes as `failure_analysis.md` section c, on the answerable set of each stage. The frozen stage reproduces the committed table (Qwen 54 / 47 / 6 / 1 / 0; GPT-5.5 34 / 17 / 1 / 14 / 2). "
           "A pair that is no longer answerable leaves the table; a known fitting product that the owner overturned no longer counts as one.\n",
           "| model | stage | answerable pairs without own pass | never retrieved | retrieved, not opened | opened, not chosen | chosen, not passing |", "|---|---|---|---|---|---|---|"]
    for m, name in MODELS:
        for st, lbl in STAGES:
            rs = [x for x in SCR[st] if x["model"] == m]
            c = Counter(x["class"] for x in rs)
            md.append(f"| {name if st == 'frozen' else ''} | {lbl} | {len(rs)} | " + " | ".join(fmt(c[x], len(rs)) for x in SC) + " |")
            for x in SC:
                add("c", st, m, x, c[x], len(rs))
    md.append("")

    # ---- the 15 rows
    fit_f, fit_3 = build_fit(F, audit), build_fit(G, audit)
    A3 = answerable(G, audit)
    new_cls = {(x["model"], x["retailer"], x["intent_id"]): x["class"] for x in SCR["r3"]}
    new_cls_x = {(x["model"], x["retailer"], x["intent_id"]): x["class"] for x in SCR["r3x"]}
    onc = fb.read(OUT / "opened_not_chosen.csv")
    ovkeys = {(c["retailer"], c["intent_id"]): c for c in ov}
    md += ["## 4. The 15 \"opened, not chosen\" rows after the overrides\n",
           "A row is counted as **resting on an overturned judge verdict** when the fitting product that put it in the class is no longer a known fitting product after the overrides. "
           "This is a **targeted sample**: the 15 rows are the pairs where the model and the judge disagreed (the agent declined or chose another product, the judge named a fit). It is not a judge error rate.\n",
           "| # | model | shop | request | frozen outcome | override that touches the fitting evidence | fitting product still known? | class after overrides | class after excluding the 4 multi-item requests |", "|---|---|---|---|---|---|---|---|---|"]
    n_over = 0
    over_pairs = set()
    out_rows = []
    for i, x in enumerate(onc, 1):
        k = (x["retailer"] if "retailer" in x else x["shop"] + "_s2", x["intent_id"])
        u = norm_url(x["fitting_product_url"])
        still = u in fit_3[k]
        mk = (x["model"], k[0], k[1])
        cls = new_cls.get(mk, "pair no longer answerable")
        clsx = new_cls_x.get(mk, "pair no longer answerable" if k[1] not in excl4 else "request excluded")
        # overrides that touch the fitting evidence of this pair (any model/draw)
        touching = [c for c in ov if (c["retailer"], c["intent_id"]) == k]
        desc = "; ".join(f"{c['model']}: {c['frozen_outcome']} -> {c['new_outcome']}" for c in touching) or "none"
        n_over += (not still)
        if not still:
            over_pairs.add(k)
        md.append(f"| {i} | {x['model']} | {x['shop']} | `{x['intent_id'][4:8]}` | {x['own_outcome']} | {desc} | {'yes' if still else '**no (overturned)**'} | {cls} | {clsx} |")
        out_rows.append((i, x["model"], x["shop"], x["intent_id"][4:8], still))
        add("rows15", "r3", x["model"], f"{x['shop']}|{x['intent_id']}|fitting_product_overturned", int(not still), 1)
    md += ["", f"**{n_over} of the 15 rows rest on an overturned judge verdict** ({len(over_pairs)} distinct pairs: " + ", ".join(f"{k[0][:-3]} `{k[1][4:8]}`" for k in sorted(over_pairs)) + "). "
           f"The other {15 - n_over} rows keep their fitting product: " + ", ".join(f"{m} {s} `{r}`" for _, m, s, r, still in out_rows if still) + ". "
           "Rows 'still known' are not confirmed as judge-correct either: the owner has not ruled on them, and two of them (the `bfb7` doors) are the owner's doubtful passes; `583f` and `1821` are multi-item requests. "
           "This is a count over a targeted sample of disagreements, not a judge error rate; the judge's agreement with the owner on 30 random rows is 28 of 30 (report section 3).", ""]

    md += ["## Inputs (sha256)\n", "Frozen inputs, matched against `FROZEN.txt` (the script aborts otherwise); the overrides file is new and not in `FROZEN.txt`.\n", "| file | sha256 | status |", "|---|---|---|",
           f"| `results/scored_v2/owner_overrides_round3.csv` | `{fb.sha(OV)}` | new, post-freeze |", f"| `results/scored_v2/opened_not_chosen.csv` | `{fb.sha(OUT / 'opened_not_chosen.csv')}` | committed output of `failure_breakdown.py` |"]
    md += [f"| `{rel}` | `{d}` | {st} |" for rel, d, st in manifest]
    md.append("")
    (OUT / "sensitivity_round3.md").write_text("\n".join(md), encoding="utf-8")
    with (OUT / "sensitivity_round3.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["section", "stage", "model", "key", "count", "denominator"], lineterminator="\n")
        w.writeheader()
        w.writerows(csv_rows)
    print(f"-> {OUT / 'sensitivity_round3.md'}; {n_over} of 15 rows overturned")


if __name__ == "__main__":
    main()
