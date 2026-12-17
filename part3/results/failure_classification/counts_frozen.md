## Count table: cause x step x model

The 290 failures of the frozen verdicts, step from the frozen fitting set, no round-3 override anywhere. Columns are the steps; cells are rows. `alt` = rows that carry the cause as `alt_cause` (not in the main counts).

### Qwen2.5-32B (195 failures)

| cause | never_retrieved | listed_not_opened | opened_not_chosen | chosen_failed | answered | no_fitting_known | total | alt_cause (also holds) |
|---|---|---|---|---|---|---|---|---|
| A_effort | 41 |  |  |  |  |  | **41** | 4 |
| P_wording |  |  |  |  |  |  | **0** | 15 |
| S_ranking |  | 6 |  |  |  |  | **6** | 32 |
| A_wrongtype |  |  |  |  | 66 |  | **66** | 13 |
| A_strict |  |  | 1 |  |  |  | **1** |  |
| P_facts |  |  |  |  | 24 | 23 | **47** | 17 |
| U_undecidable | 4 |  |  |  | 1 |  | **5** |  |
| OTHER |  |  |  |  | 29 |  | **29** |  |
| **total** | **45** | **6** | **1** |  | **120** | **23** | **195** | |

By outcome and step:

| outcome | never_retrieved | listed_not_opened | opened_not_chosen | chosen_failed | answered | no_fitting_known | total |
|---|---|---|---|---|---|---|---|
| answer_fail | 18 | 4 |  |  | 95 |  | 117 |
| answer_unverifiable | 1 | 1 |  |  | 25 |  | 27 |
| decline_wrong | 26 |  | 1 |  |  |  | 27 |
| decline_unverifiable |  | 1 |  |  |  | 23 | 24 |

### GPT-5.5 (draw 0) (95 failures)

| cause | never_retrieved | listed_not_opened | opened_not_chosen | chosen_failed | answered | no_fitting_known | total | alt_cause (also holds) |
|---|---|---|---|---|---|---|---|---|
| A_effort |  |  |  |  |  |  | **0** | 3 |
| P_wording | 3 |  |  |  |  |  | **3** | 1 |
| S_ranking | 5 | 7 |  |  |  |  | **12** | 5 |
| A_wrongtype |  |  |  |  | 5 |  | **5** | 1 |
| A_strict |  |  | 7 |  |  |  | **7** |  |
| P_facts |  |  |  |  | 6 | 42 | **48** | 7 |
| U_undecidable | 3 |  |  | 1 | 1 |  | **5** |  |
| OTHER |  |  | 5 | 1 | 9 |  | **15** | 2 |
| **total** | **11** | **7** | **12** | **2** | **21** | **42** | **95** | |

By outcome and step:

| outcome | never_retrieved | listed_not_opened | opened_not_chosen | chosen_failed | answered | no_fitting_known | total |
|---|---|---|---|---|---|---|---|
| answer_fail | 3 |  | 2 | 1 | 11 |  | 17 |
| answer_unverifiable | 1 | 2 | 3 | 1 | 10 |  | 17 |
| decline_wrong | 7 | 5 | 6 |  |  |  | 18 |
| decline_unverifiable |  |  | 1 |  |  | 42 | 43 |

## Check against `STUDY_FINAL.MD` line 135 (GPT-5.5, "page does not state it": 48 of 96)

- GPT-5.5 rows with cause `P_facts` here: **48**; `klass()` class `page_does_not_state_it` of `failure_breakdown.py`: **48**; the two sets are identical.
- Denominator: **96** non-passing GPT-5.5 runs of 480 = answer_fail 17 + answer_on_non_applicable 1 + answer_unverifiable 17 + decline_unverifiable 43 + decline_wrong 18.
- The classification covers the four outcomes of the spec: **95** rows. The study table's 96 adds the `answer_on_non_applicable` run (GPT-5.5 bagnodistile_s2 `aa6d`: it answered where the shop does not sell the type; it has no step and no codebook cause).
- Qwen Jo-Bagno `ee0f` is not in either GPT number. It is a Qwen row, and it is a failure only under the round-3 override (answer_pass -> answer_fail), so it is outside the frozen basis; GPT-5.5 has its own `ee0f` row (`answer_fail`, inside the 95).

## Rows that carry the default rule (not read by hand)

| model | shop | request | outcome | step | cause | alt_cause |
|---|---|---|---|---|---|---|
| gpt_d0 | dwelli | `00dd` | decline_wrong | opened_not_chosen | A_strict |  |
| gpt_d0 | inbagno | `6eb1` | decline_wrong | opened_not_chosen | A_strict |  |
| gpt_d0 | jobagno | `645e` | decline_unverifiable | opened_not_chosen | A_strict | P_facts |
| gpt_d0 | jobagno | `ee0f` | answer_fail | opened_not_chosen | OTHER |  |
| gpt_d0 | obi | `1d5e` | answer_unverifiable | opened_not_chosen | OTHER | P_facts |
| gpt_d0 | obi | `583f` | decline_wrong | opened_not_chosen | A_strict |  |
| gpt_d0 | obi | `6eb1` | decline_wrong | opened_not_chosen | A_strict |  |
| gpt_d0 | obi | `b6fd` | answer_unverifiable | chosen_failed | OTHER | P_facts |
| qwen | dwelli | `00dd` | decline_wrong | opened_not_chosen | A_strict |  |
