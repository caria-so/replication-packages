"""Page-repair protocol, "Which count": row-by-row reconciliation of 51 (failure_classification.csv, cause P_facts, GPT-5.5) and 48 (STUDY_FINAL.MD line 135, class "page does not state it").
No API calls; frozen verdicts only.

    python analysis/page_repair_count_reconcile.py

The 48 comes from `klass()` in analysis/failure_breakdown.py (a nested function of main(), so its decision rules are copied here unchanged); the 51 from results/scored_v2/failure_classification/failure_classification.csv.
Writes results/scored_v2/page_repair_checks/count_51_vs_48.csv (one row per GPT-5.5 draw-0 run that is in either set) and count_51_vs_48.md.
"""
from __future__ import annotations

import collections
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
import evidence_lib as ev                          # noqa: E402
import failure_breakdown as fb                     # noqa: E402

OUT = ev.OUT / "page_repair_checks"
PASSING = fb.PASSING if hasattr(fb, "PASSING") else ("answer_pass", "decline_correct", "decline_correct_filter", "not_applicable")


def main() -> None:
    F = ev.read(ev.OUT / "final_judged.csv")
    audit = ev.read(ev.OUT / "filter_audit.csv")
    A = fb.answerable(F, audit)

    def sold_answerable(r) -> bool:
        return r["shop_sells_type"] == "y" and (r["retailer"], r["intent_id"]) in A

    def klass(r) -> str:                           # copy of failure_breakdown.main().klass
        o = r["outcome"]
        if o in ("decline_correct", "decline_correct_filter") and sold_answerable(r):
            return fb.FIT
        if o in fb.PASSING:
            return ""
        if o in ("answer_fail", "decline_wrong", "answer_on_non_applicable"):
            return "agent_stated"
        if o == "answer_unverifiable" and r["how"] == "answer url not in the shop's records":
            return "instrument"
        if o in ("answer_unverifiable", "decline_unverifiable"):
            stated = "unverifiable" in r["constraints"] if o == "answer_unverifiable" else (r["judge_verdict"] == "unverifiable" or bool(r["owner_note"]))
            if not stated:
                return "unclassified"
            return "agent_unverifiable" if sold_answerable(r) else "page_does_not_state_it"
        return "unclassified"

    gpt = [r for r in F if r["model"] == "gpt_d0"]
    k48 = {(r["retailer"], r["intent_id"]): klass(r) for r in gpt}
    set48 = {k for k, v in k48.items() if v == "page_does_not_state_it"}
    C = ev.read(ev.OUT / "failure_classification" / "failure_classification.csv")
    c51 = {(r["shop"] + "_s2", r["request_id"]): r for r in C if r["model"] == "gpt_d0" and r["cause"] == "P_facts"}
    fj = {(r["retailer"], r["intent_id"]): r for r in gpt}
    set51 = set(c51)
    both, only48, only51 = set48 & set51, set48 - set51, set51 - set48
    rows = []
    for k in sorted(set48 | set51):
        r = fj[k]
        c = c51.get(k)
        rows.append({"retailer": k[0], "intent_id": k[1], "outcome": r["outcome"], "study_final_class": k48[k], "in_48": int(k in set48), "in_51": int(k in set51),
                     "classification_cause": c["cause"] if c else "", "classification_step": c["step"] if c else "", "classification_alt_cause": c["alt_cause"] if c else "", "step_frozen": c["step_frozen"] if c else "", "step_basis": c["step_basis"] if c else "", "step_frozen": c["step_frozen"] if c else "", "step_basis": c["step_basis"] if c else "",
                     "shop_sells_type": r["shop_sells_type"], "answerable_pair": int(sold_answerable(r)), "owner_note": r["owner_note"][:120]})
    import csv
    with (OUT / "count_51_vs_48.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    nonpass = sum(1 for r in gpt if klass(r) not in ("",))
    L = ["# 51 vs 48, row by row\n",
         "No API call. `analysis/page_repair_count_reconcile.py`; one row per GPT-5.5 (draw 0) run in either set: `count_51_vs_48.csv`.\n",
         "- **48** = class `page_does_not_state_it` of `STUDY_FINAL.MD` line 135, computed by `klass()` of `analysis/failure_breakdown.py` on `final_judged.csv`.",
         "- **51** = GPT-5.5 rows with cause `P_facts` in `failure_classification.csv` (the repair pool of the protocol).\n",
         f"Reproduced: the 48-class has **{len(set48)}** rows here; the 51-set has **{len(set51)}**. In both: **{len(both)}**. Only in the 48-class: **{len(only48)}**. Only in the 51-set: **{len(only51)}**.\n",
         f"Non-passing and classified runs of GPT-5.5 under `klass()` (base of the 48): {sum(1 for r in gpt if klass(r) not in ('', fb.FIT))} not passing, plus {sum(1 for r in gpt if klass(r) == fb.FIT)} scored correct on a pair where a fitting product exists "
         f"(the table's 96 = {sum(1 for r in gpt if klass(r) not in ('', fb.FIT)) + sum(1 for r in gpt if klass(r) == fb.FIT)}); the base of the 51 is the 95 frozen failures of the classification (answer_on_non_applicable out of scope).\n",
         "## Rows only in one set\n"]
    L.append("| set | run | outcome | `klass()` | classification cause (step) | answerable pair | why |\n|---|---|---|---|---|---|---|")
    for r in rows:
        if r["in_48"] != r["in_51"]:
            which = "only 48" if r["in_48"] else "only 51"
            why = []
            if r["in_51"] and r["study_final_class"] == "agent_unverifiable":
                if r["classification_step"] != r["step_frozen"]:
                    why.append(f"owner round-3 overrides removed the known fitting product (step {r['step_frozen']} on the frozen verdicts, {r['classification_step']} in round 3): `klass()` works on the frozen verdicts and gives the row to the agent; the classification works on round 3")
                else:
                    why.append("same step in both views; `klass()` gives an unverifiable outcome on a pair with a fitting product to the agent; the classification read the case by hand and put the unstated fact on the page (P_facts)")
            elif r["in_51"] and r["study_final_class"] != "page_does_not_state_it":
                why.append(f"`klass()` = {r['study_final_class'] or 'passing'}")
            if r["in_48"]:
                why.append(f"classification cause = {r['classification_cause'] or 'not a failure row'} ({r['classification_step']}); alt {r['classification_alt_cause'] or '-'}")
            L.append(f"| {which} | {r['retailer']} {r['intent_id'][-4:]} | {r['outcome']} | {r['study_final_class'] or '-'} | {r['classification_cause'] or '-'} ({r['classification_step'] or '-'}) | {r['answerable_pair']} | {'; '.join(why)} |")
    L += ["", "## Both sets by outcome\n", "| outcome | in both | only 48 | only 51 |\n|---|---|---|---|"]
    for o in sorted({r["outcome"] for r in rows}):
        L.append(f"| {o} | {sum(1 for r in rows if r['outcome'] == o and r['in_48'] and r['in_51'])} | {sum(1 for r in rows if r['outcome'] == o and r['in_48'] and not r['in_51'])} | {sum(1 for r in rows if r['outcome'] == o and r['in_51'] and not r['in_48'])} |")
    (OUT / "count_51_vs_48.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
