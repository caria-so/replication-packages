# Noise check: GPT-5.5 outcome flips between draws of the same pair

No API call. Frozen verdicts of `final_judged.csv`; script `analysis/page_repair_noise_check.py`; one row per pair in `noise_check_pairs.csv`.

Draws 1 and 2 exist for **42** pairs (the same pairs in both); draw 0 exists for all. All 42 are answerable pairs (the shop sells the type).
Draw-0 outcomes on these pairs: {'decline_correct': 9, 'decline_correct_filter': 19, 'decline_unverifiable': 5, 'answer_unverifiable': 3, 'answer_pass': 6}.

## All re-drawn pairs

### All 42 re-drawn pairs (42 pairs)

| declines out of 3 draws | pairs |
|---|---|
| 0 | 6 |
| 1 | 4 |
| 2 | 1 |
| 3 | 31 |

- Decision (answer vs decline) differs between the 3 draws: **5 of 42**.
- 1 or 2 declines out of 3, so one stray run decides whether a version reaches "at least 2 of 3": **5 of 42**.
- Outcome class (pass / fail / unverifiable / decline correct / wrong / unverifiable) differs between draws: **5 of 42**.

| draws compared | same decision | same outcome class |
|---|---|---|
| gpt_d0 vs gpt_d1 | 38 of 42 | 38 of 42 |
| gpt_d0 vs gpt_d2 | 40 of 42 | 40 of 42 |
| gpt_d1 vs gpt_d2 | 38 of 42 | 38 of 42 |

## Pairs where draw 0 was a pass (the strip pool is passes)

### Re-drawn pairs where draw 0 was `answer_pass` (6 pairs)

| declines out of 3 draws | pairs |
|---|---|
| 0 | 4 |
| 1 | 2 |
| 2 | 0 |
| 3 | 0 |

- Decision (answer vs decline) differs between the 3 draws: **2 of 6**.
- 1 or 2 declines out of 3, so one stray run decides whether a version reaches "at least 2 of 3": **2 of 6**.
- Outcome class (pass / fail / unverifiable / decline correct / wrong / unverifiable) differs between draws: **2 of 6**.

| pair | d0 | d1 | d2 |
|---|---|---|---|
| inbagno_s2 fv1_150d5f97cb99 | answer_pass | answer_pass | answer_pass |
| iperceramica_s2 fv1_150d5f97cb99 | answer_pass | answer_pass | answer_pass |
| iperceramica_s2 fv1_b6fde1ff9f82 | answer_pass | decline_correct_filter | answer_pass |
| iperceramica_s2 fv1_c201647efe26 | answer_pass | answer_pass | answer_pass |
| jobagno_s2 fv1_9bf45787c63b | answer_pass | answer_pass | answer_pass |
| obi_s2 fv1_945c612588cd | answer_pass | decline_wrong | answer_pass |

Decline rate of draws 1 and 2 on the 6 pairs where draw 0 passed: **2 of 12** runs (draw 0 is left out because the pairs were chosen for passing in it). If a stripped page changed nothing and each run declined with that rate, the chance that one case shows "at least 2 of 3" declines by noise alone would be about **7.4%** (3p²(1−p)+p³ with p = 0.17); with only 12 runs behind p this is an order of magnitude, not an estimate.

## Overlap with the strip candidates

Strip pool = 58 draw-0 passes; script-eligible (upper bound of the free count) = 20. Re-drawn pairs that are in the pool: **6**; that are script-eligible: **1**.

### Re-drawn pairs that are script-eligible strip candidates (1 pairs)

| declines out of 3 draws | pairs |
|---|---|
| 0 | 1 |
| 1 | 0 |
| 2 | 0 |
| 3 | 0 |

- Decision (answer vs decline) differs between the 3 draws: **0 of 1**.
- 1 or 2 declines out of 3, so one stray run decides whether a version reaches "at least 2 of 3": **0 of 1**.
- Outcome class (pass / fail / unverifiable / decline correct / wrong / unverifiable) differs between draws: **0 of 1**.

## The repair pool (P_facts rows) in the re-drawn pairs

8 of the 51 P_facts rows are among the 42 re-drawn pairs:

| pair | d0 | d1 | d2 |
|---|---|---|---|
| deghi_s2 4d1c | decline_unverifiable | decline_unverifiable | decline_unverifiable |
| deghi_s2 5316 | answer_unverifiable | decline_unverifiable | answer_unverifiable |
| dwelli_s2 fed5 | decline_unverifiable | decline_unverifiable | decline_unverifiable |
| jobagno_s2 1363 | decline_unverifiable | answer_pass | answer_pass |
| obi_s2 d4e4 | decline_unverifiable | decline_unverifiable | answer_unverifiable |
| obi_s2 f54a | answer_unverifiable | answer_unverifiable | answer_unverifiable |
| obi_s2 9f82 | answer_unverifiable | answer_unverifiable | answer_unverifiable |
| obi_s2 fed5 | decline_unverifiable | decline_unverifiable | decline_unverifiable |

Same outcome in all three draws: **5 of 8**. A pair that passes in another draw (`answer_pass`) has no fixed 'page does not state it' status: the label rests on one run.

## Reading

- The 42 re-drawn pairs are not a sample of the strip pool: most are pairs where draw 0 declined or failed, and only the draw-0 passes listed above are passes. The decline flip rate on them says how noisy a decline is; it does not measure how often a *passing answer* turns into a decline on a clean page, which is what the strip arm's clean runs show.
- The strip primary outcome is `declined`. A candidate is a draw-0 pass, so its clean decline count is expected to be low; the noise that matters is a pass turning into a decline between draws, visible only on the passes listed above.
- With three runs per version and a threshold of 2, a single stray run flips a case whenever the true decline rate is neither near 0 nor near 1; the share of pairs with 1 or 2 declines out of 3 is the free estimate of that exposure.
