# Hashes

Format of every `.txt`: `<sha256>  <path relative to the repository root>`, sorted by path, the same as `protocol/FROZEN.txt`. `requests.csv` is `request_id,sha256 of the request text (UTF-8)`.

| file | covers | files |
|---|---|---|
| `../protocol/FROZEN.txt` | the report, every input and verdict file of the scored run (run files, judged files, owner files, logs, answer keys, applicability, filters), the catalogue records as one aggregate | copy at `FROZEN.txt` here |
| `../protocol/FROZEN_ADDENDUM.txt` | the agent traces as two aggregates | copy at `FROZEN_ADDENDUM.txt` here |
| `requests.csv` | the 60 requests | 60 |
| `keys_sha256.txt` | the 60 answer keys | 60 |
| `inputs_sha256.txt` | `intents.jsonl`, `decline_filters.json`, `applicability.csv`, `stability_sample.csv`, `applicability_sensitivity.csv`, `judge_cache.jsonl`, `llm_usage.jsonl`, the key-threshold prompt | see file |
| `post_freeze_withheld_sha256.txt` | withheld files made **after** the freeze (not in `FROZEN.txt`): the evidence pack, `failure_analysis.*`, the round-3 failure classification and `failure_classification_frozen.csv`, `request_4298.md`, `quote_events.csv`, `strip_review.*`, `retrieved_not_opened.md`; their state on 17 December 2026 | 21 |
| `records_sha256.txt` | every saved catalogue record of the 8 shops (`harness/records/<shop>_s2/*.json`) | 57,542 |
| `index_sha256.txt` | the search index of each shop (`harness/index/<shop>_s2/`) | 24 |
| `traces_sha256.txt` | every agent trace (`harness/traces/*.jsonl`) | 1,914 |
| `raw_pages_sha256.txt` | every saved page (`harness/raw/<shop>_s2/`), the HTML the records were built from | see file |
| `release_files_sha256.txt` | every file of this package except itself | see file |

To check a withheld file you were given: take its repository path, find the line in the file above, compare with `shasum -a 256 <file>`.
