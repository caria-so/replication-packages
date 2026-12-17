# Recounts on the frozen basis (`failure_classification_frozen.csv`)

## a) A_wrongtype: right product family, narrower key type

A_wrongtype rows: **71** (Qwen 66, GPT-5.5 5).

| | answer title has the type word (`answer_title_has_type_word` = 1) | has not (= 0) | total |
|---|---|---|---|
| Qwen | 28 | 38 | 66 |
| GPT-5.5 | 3 | 2 | 5 |
| both | **31** | 40 | 71 |

## b) Qwen A_effort with P_wording as alt_cause

Qwen A_effort rows: **41**; with `P_wording` among `alt_cause`: **14**.

| alt_cause of the 41 rows | rows |
|---|---|
| S_ranking | 14 |
| (none) | 6 |
| S_ranking + A_wrongtype | 6 |
| P_wording + S_ranking | 4 |
| P_wording | 4 |
| P_wording + S_ranking + A_wrongtype | 3 |
| P_wording + A_wrongtype | 2 |
| P_wording + S_ranking + P_facts | 1 |
| A_wrongtype | 1 |
