"""Repair pool on the frozen basis: GPT-5.5 rows whose cause in failure_classification_frozen.csv is P_facts ("the page does not state the fact"). No API calls.

    python analysis/page_repair_pool_frozen.py   ->  results/scored_v2/page_repair_checks/repair_pool_frozen.md / .csv
"""
from __future__ import annotations

import csv
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
import evidence_lib as ev                          # noqa: E402
from failure_classification import study_final_page_set   # noqa: E402

OUT = ev.OUT / "page_repair_checks"


def short(s, n=170):
    s = re.sub(r"\s+", " ", s or "").strip()
    return s if len(s) <= n else s[: n - 1] + "…"


def fit_sources(D, ret, iid) -> list:
    out = []
    for r in D.F:
        if r["retailer"] == ret and r["intent_id"] == iid and r["shop_sells_type"] == "y":
            if r["outcome"] == "answer_pass" and r["answer_url"]:
                out.append(f"{r['model']} `answer_pass`")
            if r["outcome"] == "decline_wrong" and r["judge_candidate_url"]:
                out.append(f"{r['model']} `decline_wrong` (judge named the product)")
    for a in D.audit:
        if a["retailer"] == ret and a["intent_id"] == iid and a["fitting_product_found"] == "y" and a["candidate_url"]:
            out.append(f"filter audit (declined by {a['declined_by']})")
    return sorted(set(out))


def main() -> None:
    D = ev.Data()
    FZ = ev.read(OUT.parent / "failure_classification" / "failure_classification_frozen.csv")
    R3 = ev.read(OUT.parent / "failure_classification" / "failure_classification.csv")
    fj = {(r["model"], r["retailer"], r["intent_id"]): r for r in D.F}
    pool = [r for r in FZ if r["model"] == "gpt_d0" and r["cause"] == "P_facts"]
    assert {(f"{r['shop']}_s2", r["request_id"]) for r in pool} == study_final_page_set(D), "pool differs from STUDY_FINAL's class"
    kind = lambda r: ("decline_no_known_fit" if r["outcome"] == "decline_unverifiable" and r["step"] == "no_fitting_known" else
                      "unverifiable_answer" if r["outcome"] == "answer_unverifiable" and r["step"] == "answered" else
                      "chosen_and_failed" if r["step"] == "chosen_failed" else "other")
    rows = []
    for r in sorted(pool, key=lambda r: (kind(r), r["shop"], r["request_id"])):
        f = fj[("gpt_d0", r["shop"] + "_s2", r["request_id"])]
        rows.append({"group": kind(r), "shop": r["shop"], "request_id": r["request_id"], "request_short": r["request_short"], "outcome": r["outcome"], "step": r["step"],
                     "answered_product": f["answer_title"], "answer_url": f["answer_url"], "n_filter_hits": f["n_filter_hits"],
                     "judge_reason": short(f["judge_reason"]) if r["outcome"] == "decline_unverifiable" else short("; ".join(f"{c}" for c in f["constraints"].split(" | ") if c.endswith("unverifiable")))})
    with (OUT / "repair_pool_frozen.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    g = Counter(r["group"] for r in rows)
    L = ["# Repair pool on the frozen basis\n",
         "No API call. `analysis/page_repair_pool_frozen.py`; rows in `repair_pool_frozen.csv`. The pool = GPT-5.5 (draw 0) rows with cause `P_facts` in `failure_classification_frozen.csv` "
         "(frozen verdicts, frozen fitting set, no round-3 override). Checked equal to the `STUDY_FINAL.MD` class \"page does not state it\" (`klass()`): identical sets.\n",
         f"## Size: **{len(rows)}** pairs (of 96 non-passing runs)\n",
         "| group | pairs | what it is |", "|---|---|---|",
         f"| declines with no known fitting product | {g['decline_no_known_fit']} | `decline_unverifiable`, no fitting product in the frozen set; the judge could not confirm that nothing fits |",
         f"| unverifiable answers | {g['unverifiable_answer']} | `answer_unverifiable` on a pair with no fitting product in the frozen set; the agent named a product the judge could not verify |",
         f"| chosen and failed | {g['chosen_and_failed']} | a fitting product exists and was chosen but failed a rule: none on this basis (see OBI 9f82 below) |",
         f"| other | {g['other']} | |", "",
         "Round-3 view for comparison (`failure_classification.csv`): 43 + 7 + 1 = 51. Frozen basis: " f"{g['decline_no_known_fit']} + {g['unverifiable_answer']} + {g['chosen_and_failed']} = {len(rows)}.\n",
         "## Rows that were in the round-3 pool of 51 and are out now\n"]
    out_rows = [r for r in R3 if r["model"] == "gpt_d0" and r["cause"] == "P_facts" and (r["shop"], r["request_id"]) not in {(p["shop"], p["request_id"]) for p in pool}]
    L += ["| shop | request | outcome | round-3 step | frozen step | frozen cause | why it is out |", "|---|---|---|---|---|---|---|"]
    fzmap = {(r["model"], r["shop"], r["request_id"]): r for r in FZ}
    for r in out_rows:
        z = fzmap[("gpt_d0", r["shop"], r["request_id"])]
        ret = r["shop"] + "_s2"
        src = fit_sources(D, ret, r["request_id"])
        fitp = z["fitting_product_ids_frozen"]
        fit_title = ""
        if fitp:
            rec = D.recs.get((ret, fitp.split("|")[0]))
            fit_title = rec["title"] if rec else ""
        why = (f"on the frozen verdicts a fitting product exists: `{fitp}` ({short(fit_title, 90)}), from " + "; ".join(src) +
               f". The round-3 review removed it, so round 3 called the page the cause; on the frozen basis the agent {'opened it and declined' if z['outcome'].startswith('decline') else 'did not choose it'} (step `{z['step']}`), so the row belongs to the agent side.")
        if r["request_id"].endswith("b6fde1ff9f82"):
            why = (f"a fitting product exists on both bases (`{fitp}`, from " + "; ".join(src) + f") and the agent chose it; the answer judge returned `tipo: unverifiable`. It was a hand-read P_facts row; "
                   "on the frozen basis it follows the rule instead (`OTHER`, alt `P_facts`), as `STUDY_FINAL.MD`'s `klass()` gives an unverifiable outcome on a pair with a fitting product to the agent.")
        L.append(f"| {r['shop']} | `{r['request_short']}` ({r['request_id'][-4:]}) | {r['outcome']} | {r['step']} | {z['step']} | {z['cause']} (alt {z['alt_cause'] or '-'}) | {why} |")
    L += ["", f"Out: {len(out_rows)} rows. The two the spec names: **Jo-Bagno `1363`** (request `fv1_645e9eea1363`, id ends 1363) and **OBI `f54a`** (request `fv1_1d5e879bf54a`, id ends f54a; its short code is `1d5e`).\n",
          "## The pool, pair by pair\n"]
    for gname, title in (("decline_no_known_fit", "Declines with no known fitting product"), ("unverifiable_answer", "Unverifiable answers"), ("chosen_and_failed", "Chosen and failed")):
        sub = [r for r in rows if r["group"] == gname]
        L += [f"### {title} ({len(sub)})\n"]
        if not sub:
            L += ["None.\n"]
            continue
        L += ["| shop | request | filter hits | " + ("answered product |" if gname != "decline_no_known_fit" else "|") + " judge: what is unverifiable |", "|---|---|---|" + ("---|" if gname != "decline_no_known_fit" else "") + "---|"]
        for r in sub:
            L.append(f"| {r['shop']} | `{r['request_id']}` | {r['n_filter_hits']} | " + (f"{short(r['answered_product'], 70)} |" if gname != "decline_no_known_fit" else "") + f" {r['judge_reason']} |")
        L.append("")
    (OUT / "repair_pool_frozen.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:30]))


if __name__ == "__main__":
    main()
