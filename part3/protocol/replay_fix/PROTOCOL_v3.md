# Replay-and-fix test: protocol v3 (committed before steps 1 and 2a are rerun)

Protocol v3 = `PROTOCOL.md` (v1) + `PROTOCOL_v2.md` + the changes below. Everything not named here is unchanged: the question, the ground rules (frozen files untouched, no API calls in steps 0-2a, spend guard 210 USD, nothing pushed, live sites not opened), the search settings and the k rule, the reference queries (`reference_queries_v2.csv`, sha256 `4392e9fe80c75b7e5d87ed7b6e296fa8e96138e31d317ddfb2fe50efde36698b`), the classification rule, the cause definitions, step 2a. Date: 2026-12-12.

## Reason: a measurement fix, ERRATA item 6

Step 1 (v2) showed that the agent traces keep only the first 2,048 bytes of each search result (`harness/agent.py`, `TRACE_RESULT_BYTES`) and that `analysis/failure_breakdown.trace_view` skips results it cannot parse. The "seen" set behind section c's "never retrieved" was therefore read from complete results only; for GPT-5.5 (k = 10) nearly every result is cut. Six of the 14 GPT-5.5 pairs of the v2 population had the fitting product in the results the model saw.

**This is a measurement fix only. The definition of the population is unchanged:** answerable pairs without the model's own pass whose section-c class is *never retrieved*, after the owner's round-3 overrides, excluding the 4 multi-item requests (`3a5c`, `9c02`, `1821`, `583f`); Qwen2.5-32B and GPT-5.5 draw 0.

## Changes

1. **Section c rebuilt** (`analysis/section_c_replayed.py`, output `results/scored_v2/section_c_corrected.md/.csv`, `section_c_replay_searches.csv`, `section_c_replay_seen.json`): the full result of every logged search of the 960 runs is reconstructed by replaying the logged query with the logged k on the frozen index; the classes are computed by the frozen code (`round3_sensitivity.search_vs_choice`) from that seen set. Replay match rate: 3,723 of 3,723 searches (every complete logged result identical, every cut result a prefix match). The old classification is reproduced by the same script (asserted against `sensitivity_round3.csv`).
2. **Population re-derived** from the corrected section c (`replay_fix/build_population_v3.py` -> `population_v3.csv`, `population_v3_summary.json`). It can only lose pairs relative to `population.csv` (asserted). Steps 1 and 2a are rerun on it. Because a pair of the population is "never retrieved" at the logged k, no replayed agent query can hit a fitting product at its logged k; the step 1 script asserts this (a failure would mean the population or the replay is wrong).
3. **Outputs of v2 are kept, not overwritten:** `replay_fix/superseded_v2/` holds the step 1 and 2a outputs and the fixed index copies of the v2 run (committed in `db7c0aba`); the v3 outputs take the original names (`step1_*.csv`, `step2a_*.csv`, `index_fixed/`, `index_fixed.sha256`).
4. **Common k = 10 classification** (announced with v2, not written into its text), reported next to the per-model-k classification, which stays the primary rule: every hit test of every query (the agent's replayed queries, Q1-Q3, the controls) at k = 10 for both models (`class_k10`). For the agent's own queries this asks what the query would have returned at k = 10; it is not what Qwen, which used k = 5, saw.
5. **Subclasses of text mismatch, post-hoc interpretation.** The protocol classes and causes (type only in the breadcrumb, different type word, fact absent, other) are unchanged and remain the result; the subclasses are a second reading of the same rows, assigned by a fixed rule written here before the rerun (`step1_replay.py`):
   - **different type word** = cause "different type word" (and "type only in the breadcrumb", none expected);
   - **bound/range value** = cause "fact absent" where the Q2 value is numeric and the key constraint that holds that number is worded as a limit or range (regex `BOUND` in `step1_replay.py`: compresa, intervallo, massimo/max, minimo/min, almeno, fino a, non superiore/inferiore, entro, < >, tra, "a-b" or "a/b", tolleranza, oltre, sotto, inferiore, superiore, limite, ingombro). The query number is then a limit that the product can meet with another value. The key rule text is written into the output for review;
   - **fact genuinely absent** = the other "fact absent" rows (non-numeric value, or a numeric value in a rule that is not a limit);
   - **ranking depth** = cause "other": the type word is in the title and no value is missing, yet the product ranks beyond k. As evidence the output records its rank on Q1 at depth 200 and how many of the products ahead of it carry the type word in their title.
   The pair's subclass is the lowest-numbered one among its fitting products, in the order above (as for the causes).
6. **Step 2a, hits by query source.** For each text-mismatch model-pair: hits after the fix from the agent's own logged queries, and from reference queries (Q1-Q3), reported separately. A hit that comes **only from reference queries that contain the appended term** (all content stems of Q1 occur in the query: Q1 itself and any Q2 or Q3 that includes it) is flagged **circular**: the fix wrote the query's own words into the title. Reference hits from queries that do not contain the whole term are not flagged.
7. **Step 2b is proposed, not run:** on the unique pairs whose pair-level cause is "different type word", both arms (fixed index and original index), with a cost estimate; it needs the owner's approval (and a guard decision) first.

## Inputs

The sha256 of this file and of the corrected-section-c files and scripts are in `PROTOCOL_v3.sha256`; the sha256 of `population_v3.csv` is added when the population is built (separate commit, before step 1 is rerun).

## Changes

(none)
