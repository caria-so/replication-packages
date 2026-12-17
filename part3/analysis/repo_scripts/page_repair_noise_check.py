"""Page-repair protocol, free check 2: noise check (no API calls; frozen verdicts only).

    python analysis/page_repair_noise_check.py

Part III's repeated GPT-5.5 runs: draws 1 and 2 (`gpt_d1`, `gpt_d2`) exist for 42 pairs, next to draw 0 (`gpt_d0`); all rows come from results/scored_v2/final_judged.csv (frozen verdicts, with the
round-2 owner overrides that file already holds). Reported: how often the decision (answer / decline) and the outcome class flip between the three draws of the same pair, how many pairs would have
their "at least 2 of 3 runs" status decided by one stray run (1 or 2 declines out of 3), and the same restricted to the pairs that are strip candidates
(`strip_eligibility_per_pass.csv`, written by page_repair_strip_count.py).
"""
from __future__ import annotations

import collections
import csv
import itertools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
import evidence_lib as ev                          # noqa: E402

OUT = ev.OUT / "page_repair_checks"
DRAWS = ("gpt_d0", "gpt_d1", "gpt_d2")
COARSE = {"answer_pass": "answer_pass", "answer_fail": "answer_fail", "answer_unverifiable": "answer_unverifiable", "answer_on_non_applicable": "answer_fail",
          "decline_correct": "decline_correct", "decline_correct_filter": "decline_correct", "decline_wrong": "decline_wrong", "decline_unverifiable": "decline_unverifiable"}


def main() -> None:
    F = ev.read(ev.OUT / "final_judged.csv")
    by = {m: {(r["retailer"], r["intent_id"]): r for r in F if r["model"] == m} for m in DRAWS}
    pairs = sorted(set(by["gpt_d1"]) & set(by["gpt_d2"]) & set(by["gpt_d0"]))
    assert set(by["gpt_d1"]) == set(by["gpt_d2"]) == set(pairs), "draw 1 and draw 2 do not cover the same pairs"
    strip = {(r["retailer"], r["intent_id"]): r for r in ev.read(OUT / "strip_eligibility_per_pass.csv")}
    rows = []
    for p in pairs:
        dec = [by[m][p]["decision"] for m in DRAWS]
        out = [COARSE[by[m][p]["outcome"]] for m in DRAWS]
        rows.append({"retailer": p[0], "intent_id": p[1], "d0_outcome": by["gpt_d0"][p]["outcome"], "d1_outcome": by["gpt_d1"][p]["outcome"], "d2_outcome": by["gpt_d2"][p]["outcome"],
                     "declines_of_3": dec.count("decline"), "decision_flips": int(len(set(dec)) > 1), "outcome_class_flips": int(len(set(out)) > 1),
                     "d0_is_pass_candidate_pool": int(p in strip), "strip_script_eligible": int(p in strip and strip[p]["script_eligible"] == "1")})
    with (OUT / "noise_check_pairs.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    def summary(sub: list, title: str) -> list:
        n = len(sub)
        L = [f"### {title} ({n} pairs)\n"]
        if not n:
            return L + ["No pairs.\n"]
        dist = collections.Counter(r["declines_of_3"] for r in sub)
        L.append("| declines out of 3 draws | pairs |\n|---|---|")
        L += [f"| {k} | {dist.get(k, 0)} |" for k in range(4)]
        mixed = dist.get(1, 0) + dist.get(2, 0)
        L.append(f"\n- Decision (answer vs decline) differs between the 3 draws: **{sum(r['decision_flips'] for r in sub)} of {n}**.")
        L.append(f"- 1 or 2 declines out of 3, so one stray run decides whether a version reaches \"at least 2 of 3\": **{mixed} of {n}**.")
        L.append(f"- Outcome class (pass / fail / unverifiable / decline correct / wrong / unverifiable) differs between draws: **{sum(r['outcome_class_flips'] for r in sub)} of {n}**.")
        return L + [""]

    def pair_agree(sub: list) -> list:
        L = ["| draws compared | same decision | same outcome class |\n|---|---|---|"]
        for a, b in itertools.combinations(DRAWS, 2):
            ps = [(r["retailer"], r["intent_id"]) for r in sub]
            sd = sum(by[a][p]["decision"] == by[b][p]["decision"] for p in ps)
            so = sum(COARSE[by[a][p]["outcome"]] == COARSE[by[b][p]["outcome"]] for p in ps)
            L.append(f"| {a} vs {b} | {sd} of {len(ps)} | {so} of {len(ps)} |")
        return L + [""]

    d0pass = [r for r in rows if r["d0_outcome"] == "answer_pass"]
    cand = [r for r in rows if r["strip_script_eligible"]]
    L = ["# Noise check: GPT-5.5 outcome flips between draws of the same pair\n",
         "No API call. Frozen verdicts of `final_judged.csv`; script `analysis/page_repair_noise_check.py`; one row per pair in `noise_check_pairs.csv`.\n",
         f"Draws 1 and 2 exist for **{len(pairs)}** pairs (the same pairs in both); draw 0 exists for all. All {len(pairs)} are answerable pairs (the shop sells the type).",
         f"Draw-0 outcomes on these pairs: {dict(collections.Counter(r['d0_outcome'] for r in rows))}.\n",
         "## All re-drawn pairs\n"]
    L += summary(rows, "All 42 re-drawn pairs") + pair_agree(rows)
    L += ["## Pairs where draw 0 was a pass (the strip pool is passes)\n"]
    L += summary(d0pass, "Re-drawn pairs where draw 0 was `answer_pass`")
    L += ["| pair | d0 | d1 | d2 |\n|---|---|---|---|"] + [f"| {r['retailer']} {r['intent_id']} | {r['d0_outcome']} | {r['d1_outcome']} | {r['d2_outcome']} |" for r in d0pass] + [""]
    ndec = sum(by[m][(r["retailer"], r["intent_id"])]["decision"] == "decline" for r in d0pass for m in ("gpt_d1", "gpt_d2"))
    nrun = 2 * len(d0pass)
    p = ndec / nrun if nrun else 0.0
    two_of_three = 3 * p * p * (1 - p) + p ** 3
    L += [f"Decline rate of draws 1 and 2 on the {len(d0pass)} pairs where draw 0 passed: **{ndec} of {nrun}** runs (draw 0 is left out because the pairs were chosen for passing in it). "
          f"If a stripped page changed nothing and each run declined with that rate, the chance that one case shows \"at least 2 of 3\" declines by noise alone would be about **{two_of_three:.1%}** "
          f"(3p²(1−p)+p³ with p = {p:.2f}); with only {nrun} runs behind p this is an order of magnitude, not an estimate.\n"]
    L += ["## Overlap with the strip candidates\n",
          f"Strip pool = {len(strip)} draw-0 passes; script-eligible (upper bound of the free count) = {sum(1 for v in strip.values() if v['script_eligible'] == '1')}. "
          f"Re-drawn pairs that are in the pool: **{sum(r['d0_is_pass_candidate_pool'] for r in rows)}**; that are script-eligible: **{len(cand)}**.\n"]
    L += summary(cand, "Re-drawn pairs that are script-eligible strip candidates")
    C = {(r["shop"] + "_s2", r["request_id"]): r for r in ev.read(OUT.parent / "failure_classification" / "failure_classification.csv") if r["model"] == "gpt_d0" and r["cause"] == "P_facts"}
    pf = [p for p in pairs if p in C]
    L += ["## The repair pool (P_facts rows) in the re-drawn pairs\n",
          f"{len(pf)} of the 51 P_facts rows are among the 42 re-drawn pairs:\n", "| pair | d0 | d1 | d2 |\n|---|---|---|---|"]
    L += [f"| {p[0]} {p[1][-4:]} | {by['gpt_d0'][p]['outcome']} | {by['gpt_d1'][p]['outcome']} | {by['gpt_d2'][p]['outcome']} |" for p in pf]
    same = sum(1 for p in pf if len({by[m][p]['outcome'] for m in DRAWS}) == 1)
    L += ["", f"Same outcome in all three draws: **{same} of {len(pf)}**. A pair that passes in another draw (`answer_pass`) has no fixed 'page does not state it' status: the label rests on one run.\n"]
    L += ["## Reading\n",
          "- The 42 re-drawn pairs are not a sample of the strip pool: most are pairs where draw 0 declined or failed, and only the draw-0 passes listed above are passes. The decline flip rate on them says how noisy a decline is; it does not measure how often a *passing answer* turns into a decline on a clean page, which is what the strip arm's clean runs show.",
          "- The strip primary outcome is `declined`. A candidate is a draw-0 pass, so its clean decline count is expected to be low; the noise that matters is a pass turning into a decline between draws, visible only on the passes listed above.",
          "- With three runs per version and a threshold of 2, a single stray run flips a case whenever the true decline rate is neither near 0 nor near 1; the share of pairs with 1 or 2 declines out of 3 is the free estimate of that exposure."]
    (OUT / "noise_check.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
