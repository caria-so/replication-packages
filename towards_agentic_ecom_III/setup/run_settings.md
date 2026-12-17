# Run settings

All values are read from the run files (`results/scored_v2/{qwen,gpt_d0,gpt_d1,gpt_d2}_<shop>.csv`, columns `seed`, `temperature`, `model_digest`, `prompt_version`, `prompt_sha256`, `answer_keys_sha256`, `index_version`) and from the code constants named in the last column. The files are in `hashes/` (FROZEN.txt) but are withheld (they hold request text and page text); every value below was checked to be identical on every row.

| setting | Qwen2.5-32B | GPT-5.5 | source |
|---|---|---|---|
| model | `qwen2.5:32b`, local (Ollama), digest `9f13ba1299afea09d9a956fc6a85becc99115a6d596fae201a5487a03bdc4368` | `gpt-5.5-2026-04-23` (API, id logged as `openai:gpt-5.5-2026-04-23`) | `harness/agent.py` MODEL; run files |
| temperature | 0 | not set: the model refuses 0, default sampling, no reasoning effort set | run files; `harness/backends.py` |
| seed | 0 | draw 0 = seed 0 on all 60 requests; draws 1 and 2 = seeds 1 and 2 on 42 sampled pairs (seeds are sent where the API accepts them; sampling is not repeatable) | run files |
| system prompt | `prompts/system_v3.txt`, sha256 `f21b1f4cd9bc36a1100420dd0c3e43ec70f15bfc826ac2d36ca57d9890593506` | same | run files |
| answer-key set | sha256 `cfe5813f322bfd9deb237fa3220c8d344917fd72ea98537651b71ad2f655c392` (aggregate over the 60 keys, in `protocol/FROZEN.txt`) | same | run files |
| tool-call limit per request | 12 | 12 | `harness/agent.py` TOOL_BUDGET |
| tool result cut in the trace | 2,048 bytes | 2,048 bytes | TRACE_RESULT_BYTES (ERRATA item 6 on the consequence) |
| context window | 16,384 tokens | n/a | NUM_CTX |
| max output tokens | n/a | 16,000 | `harness/backends.py` |
| runs | 480 (60 requests x 8 shops) | 480 (draw 0) + 84 (draws 1 and 2, 42 pairs each) | `results/scored_v2/final_judged.csv` |

Judge: `claude-opus-4-5-20251101`, temperature 0, forced `answer` tool call, catalogue tools (the agent's two tools, read only). First pass: answer rules judged with `judge_v2_1` (up to 6 tool calls), declines with `judge_decline_v4` and a 2-call cap; re-judge of every unverifiable rule with `judge_v2_2`; re-judge of hit-declines with `judge_decline_v5` and 6 calls. Order and counts: `results/report.md`, `results/ERRATA.md`.

Dates (UTC, from the logs): catalogue crawl 2 to 5 December 2026 (`setup/shops.csv`; Bagnodistile rebuilt 8 December, `crawl_report.md`); agent runs and judge from 10 December 2026 12:00 (`EXPERIMENT_START` in `harness/scored_v2_run.py`) to 11 December; owner review 11 December; live check of handed-over pages 10 December; post-freeze checks 13 December (`results/spend/`).

Search index per shop (`index_version`): bagnodistile `975e1106bfeb832c`, deghi `0f82ab5c87ff64fa`, dwelli `a7f403ce2d1ae0e9`, ikea `09241727c06f7a67`, inbagno `69176a7a12434b5d`, iperceramica `3bc30951590f3040`, jobagno `83fb630881560e37`, obi `5e20efac8ef25844`.
