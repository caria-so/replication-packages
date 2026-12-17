# Round-3 view vs frozen basis: rows whose step or cause changes

`failure_classification.csv` (step from the round-3 fitting set, `J_error` from the round-3 overrides; 290 frozen rows + 1 `round3_added`) against `failure_classification_frozen.csv` (frozen fitting set, frozen outcomes, no override). Script `analysis/failure_classification_diff.py`; rows matched on (model, request, shop).

Rows compared: 290. Step or cause changes: **14** (Qwen2.5-32B 6, GPT-5.5 (draw 0) 8). Same step and cause, different `alt_cause` only: 0. Only in the round-3 file: 1. Only in the frozen file: 0.

Only in the round-3 file: Qwen2.5-32B jobagno `ee0f` (round3_added: answer_pass -> answer_fail). It is a failure only after the round-3 override, so it has no frozen row.

## Qwen2.5-32B: 6 rows

| shop | request | outcome | step: round 3 -> frozen | cause: round 3 -> frozen | alt_cause: round 3 -> frozen | why |
|---|---|---|---|---|---|---|
| dwelli | `00dd` | decline_wrong | opened_not_chosen (same) | J_error -> A_strict | P_facts -> - | round-3 owner override (decline_wrong -> decline_unverifiable) is not applied: the row keeps its frozen outcome and gets a rule-based cause; default rule for a row at opened_not_chosen / chosen_failed without a reading |
| obi | `1d5e` | decline_wrong | never_retrieved (same) | J_error -> A_effort | P_facts -> P_wording | round-3 owner override (decline_wrong -> decline_unverifiable) is not applied: the row keeps its frozen outcome and gets a rule-based cause |
| obi | `583f` | answer_fail | answered -> never_retrieved | A_wrongtype -> A_effort | - -> P_wording|S_ranking|A_wrongtype | fitting set: round 3 `none`, frozen `53375c59b4c2` |
| jobagno | `645e` | answer_fail | answered -> never_retrieved | OTHER -> A_effort | - -> S_ranking | fitting set: round 3 `none`, frozen `1b9b9d4d7c79` |
| inbagno | `6eb1` | decline_wrong | never_retrieved (same) | J_error -> A_effort | - -> S_ranking | round-3 owner override (decline_wrong -> decline_correct) is not applied: the row keeps its frozen outcome and gets a rule-based cause |
| obi | `6eb1` | decline_wrong | never_retrieved (same) | J_error -> A_effort | - -> P_wording | round-3 owner override (decline_wrong -> decline_correct) is not applied: the row keeps its frozen outcome and gets a rule-based cause |

Cause transitions: A_wrongtype -> A_effort ×1; J_error -> A_effort ×3; J_error -> A_strict ×1; OTHER -> A_effort ×1.

## GPT-5.5 (draw 0): 8 rows

| shop | request | outcome | step: round 3 -> frozen | cause: round 3 -> frozen | alt_cause: round 3 -> frozen | why |
|---|---|---|---|---|---|---|
| dwelli | `00dd` | decline_wrong | opened_not_chosen (same) | J_error -> A_strict | P_facts -> - | round-3 owner override (decline_wrong -> decline_unverifiable) is not applied: the row keeps its frozen outcome and gets a rule-based cause; default rule for a row at opened_not_chosen / chosen_failed without a reading |
| obi | `1d5e` | answer_unverifiable | answered -> opened_not_chosen | P_facts -> OTHER | - -> P_facts | fitting set: round 3 `none`, frozen `475e8b88c90b`; default rule for a row at opened_not_chosen / chosen_failed without a reading |
| obi | `583f` | decline_wrong | opened_not_chosen (same) | J_error -> A_strict | P_facts -> - | round-3 owner override (decline_wrong -> decline_unverifiable) is not applied: the row keeps its frozen outcome and gets a rule-based cause; default rule for a row at opened_not_chosen / chosen_failed without a reading |
| jobagno | `645e` | decline_unverifiable | no_fitting_known -> opened_not_chosen | P_facts -> A_strict | - -> P_facts | fitting set: round 3 `none`, frozen `1b9b9d4d7c79`; default rule for a row at opened_not_chosen / chosen_failed without a reading |
| inbagno | `6eb1` | decline_wrong | opened_not_chosen (same) | J_error -> A_strict | - | round-3 owner override (decline_wrong -> decline_correct) is not applied: the row keeps its frozen outcome and gets a rule-based cause; default rule for a row at opened_not_chosen / chosen_failed without a reading |
| obi | `6eb1` | decline_wrong | opened_not_chosen (same) | J_error -> A_strict | - | round-3 owner override (decline_wrong -> decline_correct) is not applied: the row keeps its frozen outcome and gets a rule-based cause; default rule for a row at opened_not_chosen / chosen_failed without a reading |
| obi | `b6fd` | answer_unverifiable | chosen_failed (same) | P_facts -> OTHER | - -> P_facts | default rule for a row at opened_not_chosen / chosen_failed without a reading; hand-read label dropped (OBI 9f82 follows the rule) |
| jobagno | `ee0f` | answer_fail | answered -> opened_not_chosen | OTHER (same) | - | fitting set: round 3 `none`, frozen `1b9b9d4d7c79`; default rule for a row at opened_not_chosen / chosen_failed without a reading |

Cause transitions: J_error -> A_strict ×4; OTHER -> OTHER ×1; P_facts -> A_strict ×1; P_facts -> OTHER ×2.

