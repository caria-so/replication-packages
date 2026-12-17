# Replay-and-fix test, step 2b-v2: protocol v4 (committed with its sha256 before any run)

Date: 2026-12-13. Owner approval (Dec 13, 10:08): spend up to **15 USD**; `CAP_USD` raised to **222** for this step only, restored to **210** afterwards; report both.

Protocol v4 = `PROTOCOL.md` + `PROTOCOL_v2.md` + `PROTOCOL_v3.md` + this file. Everything not named here is unchanged: the question, the ground rules (frozen files untouched, nothing pushed, live sites not opened), the classification, the population (`population_v3.csv`), the step-2b design (`step2b_run.py`: arms, scoring, tool budget, prompt, harness).

## What this step adds

Step 2b ran each of the 11 pairs once per arm (seed 0). With one draw per arm, a difference between the arms cannot be told from sampling variation (STUDY_FINAL.MD, "One draw per pair"). Step 2b-v2 adds two more draws per arm and reads each pair on three.

## Design

1. **Pairs:** the same 11 "different type word" pairs as step 2b (`step1_pairs.csv`, `class = text_mismatch`, `pair_subclass = different_type_word`), selected before step 2b by a post-hoc rule (PROTOCOL_v3, change 5): deghi `1d5e`, deghi `dd4c`, deghi `e1f3`, inbagno `b6fd`, inbagno `d3a7`, iperceramica `b6fd`, iperceramica `dd4c`, jobagno `1d5e`, jobagno `4298`, obi `b6fd`, obi `dd4c`. The pairs are the ones where the fix was predicted to matter; this is not a sample of all pairs, and no result is generalised beyond these 11.
2. **Arms and inputs, unchanged from step 2b:** `fixed` = `replay_fix/index_fixed/<shop>_s2` (the term Q1 appended to the titles of the fitting products), `original` = `harness/index/<shop>_s2` (the frozen index, control). Their hashes are verified at the start of the run (`index_fixed.sha256`, `INPUTS_INDEX.txt`, `FROZEN.txt`); the run aborts on a mismatch. Same system prompt `system_v3` (sha256 `f21b1f4cd9bc36a1100420dd0c3e43ec70f15bfc826ac2d36ca57d9890593506`, asserted), same harness (`harness/agent.py`, `backends.py`, `index.py`, ...: hashes in `PROTOCOL_v4.sha256`, asserted), same tool budget (12, asserted), no follow-up.
3. **Model and sampling:** `openai:gpt-5.5-2026-04-23`, **default sampling**. The harness requests temperature 0; the model refuses the parameter and the harness drops it (logged in step 2b: `backends_dropped = ['temperature']`), so sampling is the model's default. The `seed` parameter is sent and accepted; it makes a draw reproducible only at the provider's discretion and is used here as the label of the draw. **Draws: seeds 1 and 2 in both arms, 44 new runs** (11 pairs x 2 seeds x 2 arms). **Seed 0 is reused from step 2b** (`step2b/step2b_runs.csv`, sha256 `b195abfd1da65777c46f658fafd919ba0caf87725eabd71de119712e5cc749cd`; not rerun). 66 runs in total.
4. **Order:** the arm that runs first alternates by pair and by seed. Pairs are taken in the alphabetical order of step 2b (position n = 0..10); for seed s the `fixed` arm runs first when n + s is even, else the `original` arm runs first (for seed 0 this is the order used in step 2b). The two arms of a pair and seed run **back to back**; a (pair, seed) unit is scored and written to the csv only when both arms and their scoring are complete, so an abort leaves only complete units. Seed 1 is run for all 11 pairs before seed 2.
5. **Scoring, as in step 2b:** an answer whose `product_id` is a known fitting product of the pair is scored automatically as `pass_known_fitting` (no judge). Any other answer goes to the 6-call judge (`judge_v2_2` prompt, `harness.judge_v2_run.judge_constraint`, run on the ORIGINAL record, so the appended term never reaches the judge): `judged_pass` (every hard rule passes), `judged_fail`, `judged_unverifiable`. A decline, an unknown id or no answer is a miss. **A pass = `pass_known_fitting` or `judged_pass`**; `judged_unverifiable` is not a pass.

## Pre-registered reading rule (per pair)

**Primary: the pass count per arm, out of 3** (seeds 0, 1, 2). Each pair falls in exactly one class:

| class | rule |
|---|---|
| fix helped | fixed >= 2/3 and original <= 1/3 |
| fix hurt | original >= 2/3 and fixed <= 1/3 |
| both pass | fixed >= 2/3 and original >= 2/3 |
| neither | fixed <= 1/3 and original <= 1/3 |

(The four classes are exclusive and cover every pair of counts.)

**Secondary (the mechanism): per draw, did a known fitting product appear in the agent's search results within its k?** Counted from the recorded search results of the run (the list the agent received, k as the agent asked, not the 2,048-byte trace cut); reported per arm, out of 3. This is a count of draws, not a rate.

## Report (`replay_fix/step2b_v2/`)

- `step2b_v2_pairs.csv` / `.md`: one row per pair: the class, passes per arm, retrieval per arm, and the product chosen in each draw of each arm (id, title, score);
- the number of pairs in each class. **No rate and no effect size is claimed** (11 pairs, selected post hoc); the counts say how many of the 11 pairs fell in each class, nothing more;
- the total cost of the new runs, the guard restored, and the total spend.

## Cost, guard and stop rules

- **Estimate:** step 2b cost 3.35 USD for the agent and 0.61 USD for the judge over 22 runs (0.18 USD per run); 44 runs project to about **7.9 USD** (one run cost at most 0.31 USD for the agent).
- **Guard:** `CAP_USD` in `harness/judge_v2_run.py` is edited to 222.0 for the run only and restored to 210.0 right after (the code asserts 222.0 at the start; the restore is checked with `git diff`). The step's own limit is `min(CAP_USD, total at the start + 15)`; before every model call the logged total plus a margin of 0.5 USD must stay below it. At the start the logged total is 205.17, so the effective limit is 220.17.
- **Stop rule:** after seed 1 (all 11 pairs), the cost of seed 1 (agent + judge) is doubled; if the projection is **above 15 USD** the run stops and reports, and seed 2 is not run.
- **No other API call:** the summary (`step2b_v2_summary.py`) reads saved files only.

## Not claimed

The result will not show that the fix works in general, nor give a rate or an effect size. It tells, for these 11 pairs, in how many the three draws of the fixed index passed at least twice while the three draws of the original index passed at most once, and the reverse. Pairs where a fitting product is chosen in some draws only are reported as they fall; no pair is dropped or re-run.
