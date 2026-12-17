"""Build results/per_run.csv: the REDUCED per-run table of the scored run (1,044 runs).

Reads (frozen, read only): results/scored_v2/final_judged.csv, filter_audit.csv, owner_overrides_round3.csv, the run files (searches per run),
failure_classification/failure_classification_frozen.csv. Writes release/part3/results/per_run.csv.
WITHHELD inputs it never touches: request text, key text, constraint text, judge quotes, page text.

Columns
  pair_id            shop:request_hash, one request at one shop
  request_hash       the request's id, `fv1_` + a hash of the source post's URL (the request text is withheld)
  shop, model (qwen | gpt), draw (0..2; Qwen only draw 0)
  shop_sells_type    y/n: does the saved catalogue hold a product of the requested type (applicability, frozen)
  decision           answer | decline | (blank for not_applicable)
  outcome            the FROZEN outcome of final_judged.csv (judge verdicts after the re-judge and the owner's round-2 corrections)
  how                how the outcome was reached (harness label: judge per hard rule, filter, judge with filter hits, ...)
  outcome_first_pass the judge's first-pass outcome; outcome_judge = after the 6-call re-judge, before the owner's corrections
  step, cause, alt_cause   the failure classification on the frozen basis (GPT draw 0 and Qwen failures only; blank otherwise)
  answerable         1 if the pair is answerable by the report's definition (frozen verdicts)
  answerable_ext     1 if some evidence for the pair does not come from this model's own runs (the robustness rule)
  type_rule_failed   1 if the judge failed the key's type rule (`tipo`) for this answer
  n_searches         search calls in the run (from the run file)
  multi_item_request 1 for the four requests that ask for several items (3a5c, 9c02, 1821, 583f)
  outcome_round3, answerable_round3, answerable_ext_round3   the same after the owner's round-3 overrides (sensitivity only)
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis"))
import evidence_lib as ev            # noqa: E402  (frozen-input readers)
import round3_sensitivity as r3      # noqa: E402

REL = ROOT / "release" / "part3"
OUT = ev.OUT
SHOPS = ["bagnodistile", "deghi", "dwelli", "ikea", "inbagno", "iperceramica", "jobagno", "obi"]
MULTI = ("3a5c", "9c02", "1821", "583f")


def ext_flags(R, audit):
    A = r3.answerable(R, audit)
    judge_named = {(r["retailer"], r["intent_id"]) for r in R if r["shop_sells_type"] == "y" and r["outcome"] == "decline_wrong" and r["judge_candidate_url"]}
    judge_named |= {(a["retailer"], a["intent_id"]) for a in audit if a["fitting_product_found"] == "y"}
    passes = defaultdict(set)
    for r in R:
        if r["shop_sells_type"] == "y" and r["outcome"] == "answer_pass":
            passes[(r["retailer"], r["intent_id"])].add("qwen" if r["model"] == "qwen" else "gpt")
    return A, lambda k, m: (k in judge_named) or bool(passes[k] - {"qwen" if m == "qwen" else "gpt"})


def main():
    F = ev.read(OUT / "final_judged.csv")
    audit = ev.read(OUT / "filter_audit.csv")
    G, ov, excl4 = r3.load_overrides(F)
    A0, ext0 = ext_flags(F, audit)
    A3, ext3 = ext_flags(G, audit)
    gby = {(r["model"], r["retailer"], r["intent_id"]): r for r in G}
    searches = {}
    for m in ("qwen", "gpt_d0", "gpt_d1", "gpt_d2"):
        for s in SHOPS:
            f = OUT / f"{m}_{s}.csv"
            for r in ev.read(f):
                searches[(m, r["retailer"], r["intent_id"])] = r["searches"]
    fc = {(r["model"], r["shop"], r["request_id"]): r for r in ev.read(OUT / "failure_classification" / "failure_classification_frozen.csv")}
    rows = []
    for r in F:
        shop = r["retailer"].removesuffix("_s2")
        k = (r["retailer"], r["intent_id"])
        c = fc.get((r["model"], shop, r["intent_id"]), {})
        draw = 0 if r["model"] in ("qwen", "gpt_d0") else int(r["model"][-1])
        mm = "qwen" if r["model"] == "qwen" else "gpt"
        g = gby[(r["model"], r["retailer"], r["intent_id"])]
        rows.append({
            "pair_id": f"{shop}:{r['intent_id']}", "request_hash": r["intent_id"], "shop": shop, "model": mm, "draw": draw,
            "shop_sells_type": r["shop_sells_type"], "decision": r["decision"], "outcome": r["outcome"], "how": r["how"],
            "outcome_first_pass": r["outcome_first_pass"], "outcome_judge": r["outcome_judge"],
            "step": c.get("step", ""), "cause": c.get("cause", ""), "alt_cause": c.get("alt_cause", ""),
            "answerable": int(k in A0), "answerable_ext": int(k in A0 and ext0(k, mm)),
            "type_rule_failed": int("tipo:fail" in (r["constraints"] or "")),
            "n_searches": searches.get((r["model"], r["retailer"], r["intent_id"]), ""),
            "multi_item_request": int(r["intent_id"][4:8] in MULTI),
            "outcome_round3": g["outcome"], "answerable_round3": int(k in A3), "answerable_ext_round3": int(k in A3 and ext3(k, mm)),
        })
    # reduced failure-classification rows (frozen basis): no queries, evidence text, request snippets or titles
    keep = ["model", "shop", "request_id", "outcome", "step", "cause", "alt_cause", "scope", "n_searches", "k_values", "type_word_in_request", "type_word_in_queries",
            "fit_titles_with_type_word", "answer_title_has_type_word", "best_rank_own_queries", "multi_item", "run_id"]
    d = REL / "results" / "failure_classification"
    d.mkdir(parents=True, exist_ok=True)
    fr = ev.read(OUT / "failure_classification" / "failure_classification_frozen.csv")
    with (d / "failure_classification_frozen_reduced.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=keep, lineterminator="\n")
        w.writeheader()
        for r in fr:
            w.writerow({k: r[k] for k in keep})
    rows.sort(key=lambda x: (x["shop"], x["request_hash"], x["model"], x["draw"]))
    with (REL / "results" / "per_run.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows;", sum(r["answerable"] for r in rows if r["model"] == "gpt" and r["draw"] == 0), "answerable pairs (GPT draw 0 rows)")


if __name__ == "__main__":
    main()
