## Method (what a row is, how step and cause are assigned)

**Rows.** Every row of `final_judged.csv` (frozen) with model `qwen` or `gpt_d0` and outcome `answer_fail`, `answer_unverifiable`, `decline_wrong` or `decline_unverifiable`: 290 rows
(Qwen 195, GPT-5.5 draw 0 95). One more row, Qwen `jobagno ee0f`, is a failure only after the owner's round-3 override (answer_pass -> answer_fail); it is listed with `scope = round3_added`
and is not in the 290 or in the count table. The rows `answer_on_non_applicable` (Qwen 9, GPT-5.5 1) are not among the four outcomes of the spec and are not listed.

**Step** (what the run did), in the spec's vocabulary:
- Pairs with a known fitting product (the round-3 fitting set, `round3_sensitivity.build_fit`): the class of the frozen code `round3_sensitivity.search_vs_choice`, fed with the *replayed*
  search results (`section_c_replay_seen.json`, ERRATA item 6): `never_retrieved`, `listed_not_opened` (= retrieved, not opened), `opened_not_chosen`, `chosen_failed` (= chosen, not passing).
- A row the owner's round 3 overturned (its own outcome changed) has no round-3 class; its step is the frozen class (column `step_basis`).
- No known fitting product in the round-3 view: `answered` if the run answered, `no_fitting_known` if it declined (this value is not in the spec's list; a decline on a pair with no known
  fitting product has no search step to speak of). `step_frozen` keeps the class of the frozen fitting set where it differs.

**Cause**, one per row. Priority: `U_undecidable` (request 4298) > `J_error` (the row's own outcome is changed by `owner_overrides_round3.csv`) > the cause of the earliest step that applies:
- `never_retrieved`: `A_effort` if the agent ran <= 2 searches or none of its queries contains the buyer's type word; else `P_wording` if no fitting product's title contains it; else `S_ranking` if
  a fitting product is in the depth-200 list of one of the agent's own queries (past its k); else `OTHER`. When several fit, the one listed first in the codebook is the cause and the others go
  to `alt_cause`.
- `listed_not_opened`: `S_ranking`.
- `opened_not_chosen`, `chosen_failed`: read one by one (6 rows, `MANUAL` in this file, from the agent's final text, the key and the page; the seventh row at these steps, GPT-5.5 Bagnodistile 4298, is `U_undecidable` by rule).
- `answered` / `no_fitting_known`: `A_wrongtype` if the product-type rule (`tipo`) failed; `P_facts` for `answer_unverifiable` and `decline_unverifiable` (the judge's reason says the page does not state
  the fact); `OTHER` for an answer that fails another hard rule (no fitting product is known, so the right move was to decline), and for the 8 multi-item answers that name two products.
- `alt_cause`: any other cause that also holds for the row (a later-step cause such as `A_wrongtype` or `P_facts`, or, at `never_retrieved`, the codebook causes that were not chosen).

**Buyer's type word** = the first content word of the key's `product_type` (`replay_lib.content_words`; matched on stems like the index does, `replay_lib.word_in`). It is a mechanical stand-in for
"the buyer's word": the key's product type is the labeller's noun for what the buyer asked for. The check `head_in_request` (column `type_word_in_request`) says whether the request text itself contains it.

## Frozen basis (this file: `failure_classification_frozen.csv`)

One basis, the frozen verdicts of tag `scored_v2_final` (`final_judged.csv`, with the round-2 owner overrides it already holds). `owner_overrides_round3.csv` is not read: no row is `J_error`,
no row is `round3_added`, and the fitting set of a pair is the frozen one (`D.fit_frozen`: a judged-correct answer by either model in any draw, a judge-named product in a wrong decline, the
filter audit). Step = the class of `round3_sensitivity.search_vs_choice` on the frozen verdicts, fed with the replayed searches (ERRATA item 6); a failure on a pair with no frozen fitting
product is `answered` (answer) or `no_fitting_known` (decline). The causes are assigned by the rules below this heading's parent section, unchanged, with these two statements about hand reading:

- The 6 hand-read rows of `MANUAL` stay as read (they describe what the agent did, not the basis), **except OBI 9f82 (`b6fd`), whose hand-read label is dropped**: it follows the rule.
- METHOD said the rows at `opened_not_chosen` / `chosen_failed` are read one by one. On the frozen basis nine rows sit there with no reading (the rows that round 3 had overturned or moved). For them
  this file applies an explicit default, marked `rule-based (not read by hand)` in the evidence column: a **decline** after opening a product that the frozen evidence names as fitting is `A_strict`
  (that product meets every hard rule, so what the agent held against it lies outside them); an **answer** is `A_wrongtype` if `tipo` failed, else `OTHER` (described), with `alt_cause = P_facts` when
  a rule is unverifiable. This is an addition to METHOD, flagged in the report; the rows are listed at the end of `counts_frozen.md`.
