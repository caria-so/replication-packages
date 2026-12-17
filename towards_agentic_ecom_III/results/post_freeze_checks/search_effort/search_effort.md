# Check 1: search effort per model

No API calls. Script `analysis/check_search_effort.py`. Population: runs on the 407 pairs where the shop sells the type (Qwen 407, GPT-5.5 draw 0 407, draws 1 and 2: 42 each). A *search call* is one `search` tool call of the run (the run file's `searches`); *k* is the number of results the agent asked for in that call. Never-retrieved pairs: the corrected section c, round-3 stage (Qwen 42 pairs, GPT-5.5 draw 0: 11 pairs); for the GPT-5.5 draws 1 and 2 no never-retrieved set is defined, so they are shown for all runs only.

Source of k: the `search` calls of each run's trace (`harness/traces/<run_id>.jsonl`, argument `k`, default 10, clipped to 1-10 as the tool does). Consistency checks: the number of search calls read from the traces equals the run file's `searches` for all but 0 of the 898 runs; the k sequence equals the one in `section_c_replay_searches.csv` for all but 0 of the Qwen and GPT-5.5 draw 0 runs.

## Search calls per run

| group | runs | min | Q1 | median | Q3 | max | mean | runs with exactly 1 search | runs with 0 searches |
|---|---|---|---|---|---|---|---|---|---|
| Qwen2.5-32B: all runs | 407 | 1 | 1.0 | 1.0 | 2.0 | 9 | 1.59 | 288 (71%) | 0 |
| GPT-5.5 draw 0: all runs | 407 | 1 | 4.0 | 6.0 | 8.0 | 12 | 6.09 | 37 (9%) | 0 |
| GPT-5.5 draw 1: all runs | 42 | 1 | 4.0 | 5.0 | 8.0 | 12 | 5.86 | 2 (5%) | 0 |
| GPT-5.5 draw 2: all runs | 42 | 1 | 4.0 | 5.0 | 7.0 | 12 | 5.76 | 2 (5%) | 0 |
| Qwen2.5-32B: never-retrieved pairs only | 42 | 1 | 1.0 | 1.0 | 1.0 | 2 | 1.10 | 38 (90%) | 0 |
| Qwen2.5-32B: all other runs (comparison) | 365 | 1 | 1.0 | 1.0 | 2.0 | 9 | 1.65 | 250 (68%) | 0 |
| GPT-5.5 draw 0: never-retrieved pairs only | 11 | 1 | 2.5 | 4.0 | 7.5 | 10 | 4.91 | 2 (18%) | 0 |
| GPT-5.5 draw 0: all other runs (comparison) | 396 | 1 | 4.0 | 6.0 | 8.0 | 12 | 6.12 | 35 (9%) | 0 |

## k used per search call

| group | search calls | min | Q1 | median | Q3 | max | share k = 10 | share k = 5 | share k <= 5 | runs whose every search used k <= 5 |
|---|---|---|---|---|---|---|---|---|---|---|
| Qwen2.5-32B: all runs | 649 | 5 | 5.0 | 5.0 | 5.0 | 10 | 38 (6%) | 611 (94%) | 611 (94%) | 376 of 407 |
| GPT-5.5 draw 0: all runs | 2479 | 5 | 10.0 | 10.0 | 10.0 | 10 | 2358 (95%) | 121 (5%) | 121 (5%) | 8 of 407 |
| GPT-5.5 draw 1: all runs | 246 | 5 | 10.0 | 10.0 | 10.0 | 10 | 236 (96%) | 10 (4%) | 10 (4%) | 0 of 42 |
| GPT-5.5 draw 2: all runs | 242 | 5 | 10.0 | 10.0 | 10.0 | 10 | 225 (93%) | 17 (7%) | 17 (7%) | 0 of 42 |
| Qwen2.5-32B: never-retrieved pairs only | 46 | 5 | 5.0 | 5.0 | 5.0 | 10 | 1 (2%) | 45 (98%) | 45 (98%) | 41 of 42 |
| Qwen2.5-32B: all other runs (comparison) | 603 | 5 | 5.0 | 5.0 | 5.0 | 10 | 37 (6%) | 566 (94%) | 566 (94%) | 335 of 365 |
| GPT-5.5 draw 0: never-retrieved pairs only | 54 | 5 | 5.0 | 10.0 | 10.0 | 10 | 39 (72%) | 15 (28%) | 15 (28%) | 2 of 11 |
| GPT-5.5 draw 0: all other runs (comparison) | 2425 | 5 | 10.0 | 10.0 | 10.0 | 10 | 2319 (96%) | 106 (4%) | 106 (4%) | 6 of 396 |

## Distribution of search calls per run (number of runs with 1, 2, 3, ... searches)

- Qwen2.5-32B: all runs: 1 search: 288, 2 searches: 63, 3 searches: 27, 4 searches: 11, 5 searches: 6, 6 searches: 7, 7 searches: 3, 8 searches: 1, 9 searches: 1
  - k values (search calls): k=5: 611, k=10: 38
- GPT-5.5 draw 0: all runs: 1 search: 37, 2 searches: 16, 3 searches: 29, 4 searches: 57, 5 searches: 40, 6 searches: 30, 7 searches: 68, 8 searches: 37, 9 searches: 29, 10 searches: 36, 11 searches: 14, 12 searches: 14
  - k values (search calls): k=5: 121, k=10: 2358
- GPT-5.5 draw 1: all runs: 1 search: 2, 2 searches: 3, 3 searches: 4, 4 searches: 8, 5 searches: 5, 6 searches: 2, 7 searches: 6, 8 searches: 4, 9 searches: 2, 10 searches: 3, 11 searches: 1, 12 searches: 2
  - k values (search calls): k=5: 10, k=10: 236
- GPT-5.5 draw 2: all runs: 1 search: 2, 2 searches: 3, 3 searches: 5, 4 searches: 8, 5 searches: 4, 6 searches: 2, 7 searches: 8, 8 searches: 2, 9 searches: 2, 10 searches: 3, 11 searches: 1, 12 searches: 2
  - k values (search calls): k=5: 17, k=10: 225
- Qwen2.5-32B: never-retrieved pairs only: 1 search: 38, 2 searches: 4
  - k values (search calls): k=5: 45, k=10: 1
- Qwen2.5-32B: all other runs (comparison): 1 search: 250, 2 searches: 59, 3 searches: 27, 4 searches: 11, 5 searches: 6, 6 searches: 7, 7 searches: 3, 8 searches: 1, 9 searches: 1
  - k values (search calls): k=5: 566, k=10: 37
- GPT-5.5 draw 0: never-retrieved pairs only: 1 search: 2, 2 searches: 1, 3 searches: 2, 4 searches: 1, 5 searches: 1, 7 searches: 1, 8 searches: 1, 10 searches: 2
  - k values (search calls): k=5: 15, k=10: 39
- GPT-5.5 draw 0: all other runs (comparison): 1 search: 35, 2 searches: 15, 3 searches: 27, 4 searches: 56, 5 searches: 39, 6 searches: 30, 7 searches: 67, 8 searches: 36, 9 searches: 29, 10 searches: 34, 11 searches: 14, 12 searches: 14
  - k values (search calls): k=5: 106, k=10: 2319

## Reading

- Quartiles are of integer counts and use linear interpolation, so a quartile can fall between two integers. The distributions above are given in full so they can be read directly.
- The never-retrieved rows are a subset of pairs defined by the outcome (no fitting product in the agent's results), so a short search effort is part of what puts a pair there; the comparison row shows the model's other runs. No cause is claimed from this table.
- The tool budget is 12 calls per run (searches and product openings together), which caps the number of searches at 12; the agents asked for k = 5 or k = 10 only (no other value occurs).
- `tool_calls` (searches + product openings) is in `per_run.csv` next to the search count.
