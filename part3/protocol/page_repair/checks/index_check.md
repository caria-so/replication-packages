# Index check: rebuild from a new directory and replay the logged part III searches

No API call, no live page. Script `analysis/page_repair_index_check.py` (log: `index_check.log`). The production `harness.index.build` was run unchanged with its output directory pointed at `harness/index/rebuild_check_s2/` (git-ignored; the frozen indexes `harness/index/<shop>_s2/` and the records were only read). Embedding: local Ollama `bge-m3`, same digest as the frozen build.

## Result: **the rebuilt index equals the frozen one and every logged search replays identically**

- Searches replayed (Qwen2.5-32B and GPT-5.5 draw 0, query and k as logged): **3723**.
- Rebuilt index vs the agent's logged result: **3723 of 3723** identical. The trace keeps only the first 2048 bytes of each tool result, so for 2839 searches only the kept prefix of the logged list can be compared (the rest of the list is not in the log); the other 884 are compared in full.
- Rebuilt index vs the frozen index, same search, full top-k: **3723 of 3723**; full fused list of 50: **3723 of 3723**.
- Mismatching searches: **0**.

## Per shop

| shop | records | ids and order | records_hash | index_version | tokens.json bytes | vectors.npy bytes | vector rows equal | max abs diff | searches | = log | = frozen top-k | = frozen list of 50 | seconds |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ikea_s2 | 897 | same | same | same | same | same | 897 / 897 | 0 | 418 | 418 | 418 | 418 | 57 |
| deghi_s2 | 21683 | same | same | same | same | same | 21683 / 21683 | 0 | 443 | 443 | 443 | 443 | 394 |
| inbagno_s2 | 7295 | same | same | same | same | same | 7295 / 7295 | 0 | 433 | 433 | 433 | 433 | 156 |
| obi_s2 | 10396 | same | same | same | same | same | 10396 / 10396 | 0 | 427 | 427 | 427 | 427 | 194 |
| iperceramica_s2 | 7619 | same | same | same | same | same | 7619 / 7619 | 0 | 475 | 475 | 475 | 475 | 165 |
| dwelli_s2 | 6595 | same | same | same | same | same | 6595 / 6595 | 0 | 560 | 560 | 560 | 560 | 148 |
| jobagno_s2 | 2407 | same | same | same | same | same | 2407 / 2407 | 0 | 436 | 436 | 436 | 436 | 66 |
| bagnodistile_s2 | 642 | same | same | same | same | same | 642 / 642 | 0 | 531 | 531 | 531 | 531 | 42 |

## What it shows, and what it does not

- The harness reads a different catalogue directory and produces the same index, byte for byte (`tokens.json`, `vectors.npy`), and the same search results. A page edit rebuilt the same way will therefore differ from the frozen index only through the edit.
- Queries are embedded once by the same function for both indexes, so the check covers the document side (records, tokens, vectors, BM25 statistics), which is what an edited copy changes.
- It does not test the agent loop, only the search function; the agent runs are checked by the pilot.
