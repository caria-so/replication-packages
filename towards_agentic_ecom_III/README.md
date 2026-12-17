# Part III disclosure package: "Towards evaluating agentic ecommerce readiness. Two agents, eight shops, sixty requests"

Published at: https://github.com/caria-so/replication-packages/tree/main/towards_agentic_ecom_III

This folder lets a reader check where the findings of the paper come from, without access to the private repository. It holds the protocol, the setup, the scored results (reduced to what carries no request text and no page text), one evidence card for every case quoted in the paper, the data behind each figure, the analysis scripts, and the SHA-256 of **every** frozen file, released or not. The working repository stays private; this package discloses the sources of the findings and stands on its own: every link in it is relative and points to a file inside this folder.

## The study in four lines

Sixty buyer requests (written by real people, Italian or German, drawn from public forum posts) were put to two shopping agents, Qwen2.5-32B (local) and GPT-5.5 (API), at eight Italian bathroom retailers (Bagnodistile, Deghi, Dwelli, IKEA, InBagno, Iperceramica, Jo-Bagno, OBI). The agents worked only on saved copies of each shop's catalogue (crawled 2 to 5 December 2026), through two tools (search, open a product). Claude Opus 4.5 judged every answer and every decline against an answer key frozen before the crawl; the owner reviewed the judge on an audit sheet. 480 pairs per model, 407 scored.

## Where this release stands

| | |
|---|---|
| frozen run | tag `scored_v2_final` (tag object `47d5dba8199fa2309ea5fccebfc92922b062d1bb`, commit `d4a28b4a2a854aaa2cdd529c56c77a240dd10e4f`) |
| frozen basis | `results/report.md` (sha256 `ebc7bbced8bc4acdff159582a3b52e6ed73a977a8d5ae89fd45a07cef9c15d7e`, first file line of `protocol/FROZEN.txt`) and `final_judged.csv` (withheld; sha256 `752ca421da05ba96c10ae0a9061c862deab004a8817c1d8acd2a54cbbab8f273`) |
| repository commit this package was built on | `97b0a082920db3bed02ee1beadfd99d1258dd45b` |
| first release commit | `dac43868386648b54f8a24569b9a5e54025749f1` |
| built | 17 December 2026, locally, no API call, no live site opened; updated the same day, three times (third update: `protocol/runbook_kill_criteria_excerpt.md`; second update: count-only files `evidence/S1_dwelli_price_zero.md`, `evidence/S2_deghi_javascript.md`, `results/pilot_summary.md`, buyer fragment restored on card F4b; first update: author named in `LICENSE`, `CITATION.cff` and the page-repair protocol byline; the study protocol and `protocol/README.md` added; `FOOTNOTE_MAP.md`, `analysis/paper_numbers.py` and `results/paper_numbers.csv` added) |

**About the ids above.** Every commit id and tag in this package (`scored_v2_final`, `d4a28b4a…`, `97b0a082…`, `dac43868…`, and those named in the copied reports, for example `a8ce2c85`) refers to the **private working repository**, which readers cannot open. They are there so that the author, and anyone later given access, can tie each file to a point in that history. **The public check is the SHA-256 hashes**: `hashes/release_files_sha256.txt` fixes the exact content of every file of this package, and `protocol/FROZEN.txt` and `hashes/` fix the frozen run and the withheld inputs.

**About paths.** The copied frozen files (`report.md`, `ERRATA.md`, `FROZEN.txt`, the protocols, the check reports) and the scripts name files by their path in the private repository (`results/scored_v2/...`, `harness/...`, `answer_keys_v2/...`), because they were copied byte for byte and the hashes depend on it. `FOOTNOTE_MAP.md` (second table) says which file of this package each such path corresponds to, or that it is withheld. `python analysis/check_package.py` confirms that no link of this package leaves the folder.

## What is in it

| folder | content |
|---|---|
| `protocol/` | `FROZEN.txt` and `FROZEN_ADDENDUM.txt` (the freeze); the replay-fix protocols v2 to v4 with their hashes and step reports; the working study protocol v0.2 (`study_protocol_v0.2_draft.md`, with `README.md` saying what status it has); the two kill-criteria rows of the runbook that the paper relies on (`runbook_kill_criteria_excerpt.md`; the rest of the runbook is not released); the page-repair protocol draft and its pre-freeze checks (strip eligibility, noise, index rebuild, the 51 vs 48 reconciliation, repair pool, local matches, typed candidates) |
| `setup/` | agent system prompt (`system_v3`), judge prompts (`judge_v2_1`, `judge_v2_2`, `judge_decline_v4`, `judge_decline_v5`), key-drafting prompt, tool schemas, run settings (models, versions, temperature, lookup cap, dates, seeds), the key schema and threshold rule, the keys of the 16 requests quoted in the paper, the shop list with crawl dates, record counts and filter-miss rates, the filter-miss audit, applicability (which shop sells which type), the stability sample |
| `results/` | the frozen report and `ERRATA.md`; the reduced per-run table (`per_run.csv`, 1,044 runs) and the recompute check (`recompute_report.md`); failure classification on the frozen basis; owner-review sensitivity, section c corrected, post-freeze checks, naming test, handoff and freshness check, the pilot summary (`pilot_summary.md`), judge audit sheet (47 rows), the owner's marks and overrides, spend log with totals |
| `evidence/` | 21 cards, one per case quoted in the paper: request id, shop, product, URL, save date, the exact quoted lines and where each was found; plus two count-only files for the paper's "smaller facts" (`S1_dwelli_price_zero.md`, `S2_deghi_javascript.md`) |
| `figures/` | the CSV behind each of the five figures and an SVG of each |
| `analysis/` | the scripts; which inputs each needs and which are withheld (`analysis/README.md`) |
| `hashes/` | SHA-256 of every frozen file: requests, keys, saved catalogue records, search indexes, agent traces, saved pages, plus the released files |
| `FOOTNOTE_MAP.md` | for each file the paper's footnotes and text cite: the file of this package that backs the claim, or "withheld"; and the map from private-repository paths to package paths |
| `CITATION.cff` | how to cite the package |
| `SCRUB_REPORT.md` | what was checked for before release (keys, paths, names, e-mails, post text, page HTML, live-site fields) and every hit |

## What is withheld, and why

| withheld | why | where its hash is |
|---|---|---|
| the 60 requests (text) | publishing them would use them up for future runs of the benchmark; they are quotes of forum posts | `hashes/requests.csv` (sha256 of each request text), `hashes/inputs_sha256.txt` |
| 44 of the 60 answer keys | a key repeats its request's constraints; the 16 keys of the requests quoted in the paper are released | `hashes/keys_sha256.txt`, `protocol/FROZEN.txt` |
| saved catalogues (records, pages), search indexes | the retailers' content | `hashes/records_sha256.txt`, `hashes/raw_pages_sha256.txt`, `hashes/index_sha256.txt` |
| agent traces (1,914) | they hold page text | `hashes/traces_sha256.txt`, `protocol/FROZEN_ADDENDUM.txt` |
| run files and judged files (`qwen_*`, `gpt_*`, `judged_*`) | request text, page text and long judge quotes | `protocol/FROZEN.txt` |
| harness code (agent loop, tools, index, crawl, judge runner) | on request | the tag `scored_v2_final` of the private repository fixes it; no hash of the code is published beyond that |
| the full evidence pack, `request_4298.md`, `strip_review.md`, `retrieved_not_opened.md`, `answer_key_thresholds_v1.txt` | they contain request text or page text; the quoted lines are on the cards | `hashes/post_freeze_withheld_sha256.txt` (state on 17 December; these files are not in the freeze) |
| the pilot run (requests, keys, run files) | outside the study; its requests, keys and judge differ from the main run's | `results/pilot_summary.md` gives its counts |

## How to verify the hashes

* **The freeze.** `protocol/FROZEN.txt` lists `<sha256>  <path>` for the report and for every input and verdict file of the run. A person who is given the withheld files checks them with `shasum -a 256 -c` from the repository root (paths are relative to it). The catalogue records are a single aggregate there; `hashes/records_sha256.txt` lists every record file.
* **The released frozen files.** `results/report.md` is byte-identical to the file with the hash on the first line of `protocol/FROZEN.txt`: `shasum -a 256 results/report.md`.
* **Requests.** `hashes/requests.csv` gives the sha256 of each request's UTF-8 text. Anyone who is later shown a request can check it is the one that was used; the id (`fv1_` + a hash of the source post's URL) is the join key across every file.
* **Traces.** `hashes/traces_sha256.txt` lists each trace file; `FROZEN_ADDENDUM.txt` has the two aggregates.
* **This package.** `hashes/release_files_sha256.txt` lists every released file. Derived files (`per_run.csv`, the reduced tables, the evidence cards) are not in the freeze: they are built by the scripts of `analysis/` from frozen inputs, and `results/recompute_report.md` shows that the paper's numbers come out of them.

## How to request the withheld material

Researchers and retailers can ask the author for access to the requests, the keys, the saved catalogues, the traces and the harness (address on the paper). A shop in the study can ask for its own results. Whoever receives withheld files checks them against `hashes/` before use.

## Do the paper's numbers recompute?

`python analysis/recompute_headlines.py` (standard library only, from this folder) checks the paper's numbers against `results/` and writes `results/recompute_report.md`. See that file for the list; numbers that cannot be recomputed from the release are marked there.

`analysis/paper_numbers.py` is the author's row-by-row check of the paper's text against the frozen basis; its output is `results/paper_numbers.csv` (one row per number: as written, recomputed, status). It also reads inputs of the private repository (requests, saved records, the author's notes), so it runs only there; the CSV is released so the check can be read. Rows marked "not recomputable" are the withheld inputs, external citations and planned figures.

## Paper section and finding to files

| paper | files |
|---|---|
| Abstract, 3.1 (the run, shops, agents, judge, cost) | `setup/run_settings.md`, `setup/shops.csv`, `setup/crawl_report.md`, `setup/applicability_reduced.csv`, `setup/stability_sample.csv`, `setup/prompts/`, `setup/tool_schemas.json`, `setup/keys/`, `results/judge_audit_sheet_reduced.csv`, `results/spend/`, `hashes/` |
| 3.2 (definitions: pair, key, verdict, answerable, task success) | `results/report.md`, `setup/threshold_rule.md`, `setup/keys/README.md` |
| Finding 1 + Figure 1 (model difference, robustness) | `results/per_run.csv` (`answerable`, `answerable_ext`), `figures/fig1_task_success.*`, `evidence/F1a.md`, `F1b.md` |
| Finding 2 + Figure 2 (weaker agent answers anyway) | `results/per_run.csv`, `figures/fig2_outcomes.*`, `evidence/F2a.md` to `F2d.md` |
| Finding 3 + Figure 3 (searches once) | `results/post_freeze_checks/search_effort/`, `results/section_c_corrected.*`, `figures/fig3_searches.*`, `evidence/F3a.md`, `F3b.md` |
| Finding 4 + Figure 4 (stronger agent too strict) | `results/section_c_corrected.*`, `results/sensitivity_round3.*`, `results/owner_overrides_round3.csv`, `figures/fig4_where_lost.*`, `evidence/F4a.md` to `F4c.md` |
| Finding 5 (numbers that do not say what they measure) | `results/post_freeze_checks/request_4298/verdicts.csv`, `evidence/F5a.md` to `F5d.md` |
| Finding 6 + Figure 5 (naming test) | `results/naming_test/naming_test_pairs.csv`, `protocol/replay_fix/PROTOCOL_v4.md`, `protocol/replay_fix/step2b_v2_pairs.md`, `figures/fig5_naming_test.*`, `evidence/F6a.md`, `F6b.md`, `results/spend/` |
| Finding 7 (the judge has to be checked) | `results/judge_audit_sheet_reduced.csv`, `results/owner_marks.csv`, `results/owner_overrides*.csv`, `results/owner_review_round2_reduced.csv`, `results/ERRATA.md`, `results/post_freeze_checks/quote_recount/`, `evidence/F7a.md` to `F7d.md` |
| 5 (failure classification) | `results/failure_classification/` (`failure_classification_frozen_reduced.csv`, `counts_frozen.*`, `recount_frozen.md`, `diff_round3_vs_frozen.md`, `METHOD_frozen.md`), `results/per_run.csv` (`step`, `cause`, `alt_cause`) |
| 6 (tables in full, multi-item requests, after the owner review) | `results/report.md`, `results/per_run.csv`, `results/sensitivity_round3.*`, `results/ERRATA.md` |
| 6 (handoff and freshness) | `results/handoff/handoff_checked_reduced.csv` |
| 6 (smaller facts) | `evidence/S1_dwelli_price_zero.md` (Dwelli price of 0: counts), `evidence/S2_deghi_javascript.md` (Deghi, plain and rendered fetch: true/false per page); the saved records and pages are withheld, hashes only |
| 7 (discussion) | the files of findings 3, 4 and 6 |
| 8 (limitations: judge, repair study) | `protocol/page_repair/` |
| 9 (data) | this README, `hashes/` |

## Licence

Data and text: CC BY 4.0. Scripts: MIT. Copyright (c) 2026 Federico Caria. See `LICENSE`. Quoted lines of retailers' pages on the evidence cards remain the retailers' content, quoted for verification.
