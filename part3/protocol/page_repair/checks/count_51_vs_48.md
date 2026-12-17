# 51 vs 48, row by row

No API call. `analysis/page_repair_count_reconcile.py`; one row per GPT-5.5 (draw 0) run in either set: `count_51_vs_48.csv`.

- **48** = class `page_does_not_state_it` of `STUDY_FINAL.MD` line 135, computed by `klass()` of `analysis/failure_breakdown.py` on `final_judged.csv`.
- **51** = GPT-5.5 rows with cause `P_facts` in `failure_classification.csv` (the repair pool of the protocol).

Reproduced: the 48-class has **48** rows here; the 51-set has **51**. In both: **48**. Only in the 48-class: **0**. Only in the 51-set: **3**.

Non-passing and classified runs of GPT-5.5 under `klass()` (base of the 48): 96 not passing, plus 2 scored correct on a pair where a fitting product exists (the table's 96 = 98); the base of the 51 is the 95 frozen failures of the classification (answer_on_non_applicable out of scope).

## Rows only in one set

| set | run | outcome | `klass()` | classification cause (step) | answerable pair | why |
|---|---|---|---|---|---|---|
| only 51 | jobagno_s2 1363 | decline_unverifiable | agent_unverifiable | P_facts (no_fitting_known) | 1 | owner round-3 overrides removed the known fitting product (step opened_not_chosen on the frozen verdicts, no_fitting_known in round 3): `klass()` works on the frozen verdicts and gives the row to the agent; the classification works on round 3 |
| only 51 | obi_s2 f54a | answer_unverifiable | agent_unverifiable | P_facts (answered) | 1 | owner round-3 overrides removed the known fitting product (step opened_not_chosen on the frozen verdicts, answered in round 3): `klass()` works on the frozen verdicts and gives the row to the agent; the classification works on round 3 |
| only 51 | obi_s2 9f82 | answer_unverifiable | agent_unverifiable | P_facts (chosen_failed) | 1 | same step in both views; `klass()` gives an unverifiable outcome on a pair with a fitting product to the agent; the classification read the case by hand and put the unstated fact on the page (P_facts) |

## Both sets by outcome

| outcome | in both | only 48 | only 51 |
|---|---|---|---|
| answer_unverifiable | 6 | 0 | 2 |
| decline_unverifiable | 42 | 0 | 1 |
