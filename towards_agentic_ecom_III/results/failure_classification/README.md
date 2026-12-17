> **Release note (17 December 2026).** This is the README of the private repository, copied with this note added at the top. It names files that are
> not all in this package. Where each one stands:
>
> | named below | in this package |
> |---|---|
> | `__OUTPUT-DOCS/failure_classification.md` (the spec) | withheld; the rules it states are in `METHOD_frozen.md` |
> | `failure_classification.csv` (round-3 view, one row per failure, with evidence text) | **withheld** (page and request text). Released instead: `failure_classification_frozen_reduced.csv` (frozen basis, free-text columns dropped) |
> | `failure_classification_counts.md` / `.csv` (round-3 view) | not released. Frozen basis: `counts_frozen.md` / `.csv` |
> | `spot_check_20_rows.md` | **withheld** (full evidence cards: request and page text) |
> | `confirmations.md` | **withheld** (request and page text) |
> | `METHOD.md` (round-3 view) | not released. Frozen basis: `METHOD_frozen.md` |
> | `analysis/failure_classification.py`, `analysis/failure_classification_checks.py` | released as `../../analysis/repo_scripts/failure_classification.py` and `failure_classification_checks.py`; they need withheld inputs |
> | `owner_overrides_round3.csv` | released as `../owner_overrides_round3.csv` |
>
> The headline table and the numbered notes below describe the round-3 view. The paper uses the frozen basis (`counts_frozen.md`; `diff_round3_vs_frozen.md` lists what differs).

# Failure classification (part III): what is here

Spec: `__OUTPUT-DOCS/failure_classification.md`. Read-only; no API calls; nothing frozen touched; nothing pushed. Produced by `analysis/failure_classification.py` and `analysis/failure_classification_checks.py`.

| file | what |
|---|---|
| `failure_classification.csv` | one row per failure (290 frozen rows + 1 row flagged `scope = round3_added`), the columns of the spec first, helper columns after |
| `failure_classification_counts.md` / `.csv` | the count table cause x step x model, and outcome x step |
| `spot_check_20_rows.md` | 10 random rows per model, classification plus the full evidence card |
| `confirmations.md` | part 4: (a) naming-test set, (b) Qwen single searches, (c) GPT-5.5 wrong type, (d) the figures of the spec |
| `METHOD.md` | how step and cause were assigned |

## Headline

| cause | Qwen2.5-32B | GPT-5.5 (draw 0) | both |
|---|---|---|---|
| A_effort | 36 | 0 | 36 |
| P_wording | 0 | 3 | 3 |
| S_ranking | 6 | 12 | 18 |
| A_wrongtype | 67 | 5 | 72 |
| A_strict | 0 | 2 | 2 |
| P_facts | 47 | 51 | 98 |
| J_error | 4 | 4 | 8 |
| U_undecidable | 5 | 5 | 10 |
| OTHER | 30 | 13 | 43 |
| **total** | **195** | **95** | **290** |

## What to know before reading the table

1. **One cause per row, tie-break = the codebook's order.** Where two causes of the same step fit, the one listed first is the cause and the other is in `alt_cause`. Example: a Qwen run with one search that did use the buyer's word and whose fitting title lacks it is `A_effort` with `alt_cause = P_wording`. `A_effort` therefore swallows every single-search run (Qwen ran one search in 38 of its 42 never-retrieved pairs): `P_wording` as a primary cause appears only where the agent searched more than twice.
2. **`S_ranking` at `never_retrieved` is literal**: the fitting product is in the depth-200 list of one of the agent's own queries but past its k. 5 rows; the best ranks are 7, 17, 27, 30, 109 (a rank beyond ~50 is outside the production pool of 50: the product could not have been seen with any k <= 10). `best_rank_own_queries` is in the CSV.
3. **`A_wrongtype` means the key's `tipo` rule failed.** In 32 of the 72 rows the answered title contains the key's type word, and the key's `tipo` rule is narrower than the noun ('miscelatore a parete', 'WC sospeso rialzato', 'lavabo da incasso sottopiano', 'vasca da bagno angolare con pannello'): the product is of the right family, the wrong subtype. The column `answer_title_has_type_word` marks them.
4. **`OTHER` = 43 rows.** 35 are answers of the right type that fail another hard rule on a pair with no known fitting product (the right move was to decline); 6 are multi-item requests whose answer names two products (no single page to judge); the other 2 are GPT-5.5 choice errors with the fitting product opened (`da7b`, `bfb7`); `1821` is counted with the multi-item rows. The codebook has no code for "answered although declining was right"; I did not add one.
5. **Deviations from the spec's lists** (all marked in the file): `step = no_fitting_known` is a sixth step value (a decline on a pair with no known fitting product has no search step); request 4298 is `U_undecidable` for the ten failure rows that rest on the 80 mm / 8 cm depth rule, **not** for Qwen's Dwelli 4298 answer (wrong product type, `A_wrongtype`); `J_error` is used only where the row's own outcome is changed by `owner_overrides_round3.csv` (8 rows: 4 become `decline_correct`, 4 become `decline_unverifiable`); the round-3 overrides that make a fitting product disappear from *other* rows change those rows' step (to `answered` / `no_fitting_known`), recorded in `step_frozen`, but not their cause.
6. **Round 3 is a sensitivity, not a correction** (report, ERRATA item 5): the table follows the round-3 view for the step, and the frozen outcomes for who failed. One row is a failure only under round 3 (Qwen Jo-Bagno `ee0f`, answer_pass -> answer_fail) and is listed with `scope = round3_added`, outside the 290.
7. **Not read by hand:** the 195 + 95 rows were assigned by the rules in `METHOD.md`; only the 6 rows at `opened_not_chosen` / `chosen_failed` that are not 4298 were read one by one (`MANUAL` in the script). The 20 rows of `spot_check_20_rows.md` are for you to check the rules, not a validation of them.
