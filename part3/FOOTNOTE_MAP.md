# Footnote map: which file of this package backs each citation of the paper

Written 17 December 2026 against the paper text exported on 17 December (first export; the final export was checked in section 5), "Towards evaluating agentic ecommerce readiness. Two agents, eight shops, sixty requests". Footnote labels are the `[^N]` labels of that export. The paper was not changed. Updated the same afternoon (rows for the Dwelli, Deghi and pilot claims, F4b).

Status words: **released** = the file is in this package, byte for byte; **reduced** = a released file built from the frozen one with free-text columns dropped; **withheld** = not in this package, its SHA-256 is in `hashes/`; **no file** = nothing in the package backs the claim.

## 1. Citations of files that are not released whole

These are the four the owner asked about, plus the other places where the paper names a file that is withheld or only partly released.

| paper | cites | what backs the claim in this package | status |
|---|---|---|---|
| §4 intro (before finding 1) | "the study's evidence pack": the full evidence for every case, quoted from the saved files | `evidence/F1a.md` to `F7d.md`: 21 cards, one per case quoted in the paper (plus `S1_dwelli_price_zero.md` and `S2_deghi_javascript.md` for the two smaller facts) (request id, shop, product, URL, save date, the quoted lines and where each was found). The cards use the paper's finding numbers (F1 to F7). The pack's numbering is not the paper's: it has no naming-test file, its finding 6 is the judge audit (the paper's finding 7), and its findings 3 and 4 are in the other order. Its findings 1, 2 and 5 carry the same numbers as in the paper. The pack itself (7 files, with request text, page text and complete lists) is **withheld**; hashes in `hashes/post_freeze_withheld_sha256.txt` | cards **released**; pack **withheld** |
| [^31] | `failure_analysis.md`, section b | `results/per_run.csv` (columns `model`, `outcome`, `answerable`, `type_rule_failed`) gives every number of section b: Qwen 117 failed answers, 95 of them on pairs with no known fitting product (`answerable = 0`), 66 of those with the type rule failed; GPT-5.5 17 / 11. `results/recompute_report.md` rows F2 and 6/F2 recompute them. `results/ERRATA.md` item 4 describes the attribution rule. `failure_analysis.md` itself is **withheld** (it names products and URLs) | numbers **released** (reduced); file **withheld** |
| [^31] | "The 66 cases are listed one by one in the evidence pack, finding 2" | the 66 rows, by request id and shop, with no title or URL: `results/per_run.csv` filtered to `model = qwen`, `outcome = answer_fail`, `answerable = 0`, `type_rule_failed = 1`. The list with request text, product titles and URLs is in the pack, **withheld**. Three of the 66 are on the cards `F2a.md` to `F2c.md` (`F2d.md` is an answer on a pair where the shop does not sell the type, so it is not one of the 66) | ids **reduced**; titles **withheld** |
| §6 "Smaller facts" (price on request) | "evidence pack, smaller facts": 1,334 of Dwelli's 6,595 pages with a structured price of 0 | `evidence/S1_dwelli_price_zero.md` (counts only, with the script `analysis/build_smaller_facts.py`): 6,595 records, 5,261 with a price, 1,334 without; all 1,334 have an offer price of 0 in their JSON-LD. **The file adds one fact the paper does not state:** 8 further pages also say 0 in their structured data but carry a price from the visible page, so 1,342 pages say 0; the paper's 1,334 counts the pages that end up with no price. The saved records themselves stay **withheld** (`hashes/records_sha256.txt`) | counts **released**; records **withheld** |
| §6 "Smaller facts" (JavaScript) | none named | `evidence/S2_deghi_javascript.md`: 54 Deghi pages saved both by a plain fetch (the void first recall sample) and by the rendered crawl; for each, breadcrumb and specification table present in each copy (true/false, URLs, no HTML). Result: the plain copy has neither on 54 of 54; the rendered copy has both on 53 of 54; 1 page (`/plain-mensolone-sospeso`) has neither in either copy. `setup/crawl_report.md` states the same and the engines. Pages **withheld** | table **released**; pages **withheld** |
| [^34] | "Evidence pack, finding 5": the fields scanned | each card `F5a.md` to `F5d.md` states, for each quoted line, the field of the saved record it was found in; the field list (title, breadcrumb, price, availability, structured data, specification table, description, schema description, variants, plus the visible page text) is the function `fields_of` in `analysis/repo_scripts/evidence_lib.py`. The pack's finding 5 file is **withheld** | cards and script **released**; pack **withheld** |
| [^38] | `failure_classification/`, `failure_classification.csv` (one row per failure), `failure_classification_frozen.csv` (commit `a8ce2c85`), `METHOD_frozen.md` | `results/failure_classification/`: `METHOD_frozen.md`, `counts_frozen.md` and `.csv`, `recount_frozen.md`, `diff_round3_vs_frozen.md` **released**; `failure_classification_frozen_reduced.csv` is the frozen-basis file with the same rows (290) and its free-text columns (queries, evidence, titles) dropped; the same causes and steps are columns of `results/per_run.csv`. `failure_classification.csv` (round-3 view, with evidence text) and `failure_classification_frozen.csv` (with evidence text) are **withheld**; hashes in `hashes/post_freeze_withheld_sha256.txt`. The commit id `a8ce2c85` is in the private repository, so the hash is the public check. The folder's `README.md` carries a release note at the top saying which files it names are withheld | **released** (reduced); full files **withheld** |
| [^38] | "Nine rows ... assigned by a default rule, not read by hand" | the rule is in `results/failure_classification/METHOD_frozen.md` and `analysis/repo_scripts/failure_classification.py` (`MANUAL` lists the rows read by hand); the list of the nine is in `counts_frozen.md`; the per-row flag ("rule-based (not read by hand)") is in the evidence column of the withheld `failure_classification_frozen.csv` | rule and list **released**; flag **withheld** |
| not in the paper text of 17 December | `request_4298.md` (the depth quotes of request 4298) | the paper no longer cites it, and the OBI URL is now in the text (see section 4 below). If a later version cites it: `results/post_freeze_checks/request_4298/verdicts.csv` (every verdict, `verdicts.csv` is the frozen check's own csv) and `evidence/F5b.md` back the 80 mm / 8 cm facts; `request_4298.md` is **withheld** (request text and quotes), hash in `hashes/post_freeze_withheld_sha256.txt` | csv and card **released**; file **withheld** |

## 2. Citations of files that are released (path as the paper writes it, and where it is here)

| paper | cites | file here | status |
|---|---|---|---|
| §3.1 [^21] | keys frozen and hashed before the crawl; "hashes will be published" | `protocol/FROZEN.txt` (hash of every key), `hashes/keys_sha256.txt`. The date (2 December) rests on the tag `answer_keys_v2_frozen` of the private repository: no file here shows it | hashes **released**; date **no file** |
| §3.1 [^22] | 6.0% of 200 rejected Jo-Bagno URLs were bathroom products; coverage of the five filtered shops | `setup/shops.csv` and `setup/crawl_report.md` (miss rates and estimated missed products per shop, copied from the crawl report). The 200 sampled URLs are **withheld**, so the rates are not recomputable | **released** (figures); sample **withheld** |
| §3.1 [^23], §6 handoff | live check on 10 December of every handed-over page (`results/scored_v2/*_checked.csv`, frozen, outside the report) | `results/handoff/handoff_checked_reduced.csv` (check fields only, pages keyed by a hash of the URL). The 32 original `*_checked.csv` files are hashed in `protocol/FROZEN.txt`; live prices, titles and URLs are withheld | **reduced** |
| §3.1 [^24] | applicability (which shop holds the type), 13 doubtful pairs | `setup/applicability_reduced.csv`, `setup/applicability_sensitivity_reduced.csv` | **reduced** |
| §3.1 [^25], [^26] | sampling, seeds, model versions, tool-call limit, judge model | `setup/run_settings.md`, `setup/prompts/`, `setup/tool_schemas.json` | **released** |
| §3.1 [^27], §8 | audit sheet of 47 rows, owner marks, the model pre-review | `results/judge_audit_sheet_reduced.csv`, `results/owner_marks.csv`, `results/owner_overrides*.csv`, `results/owner_review_round2_reduced.csv`. The pre-review notes were not saved: **no file** | **released** / **no file** |
| §3.1 [^28] and the pilot sentence before it | the pilot: 18 requests at 4 shops, Qwen, 10 of 19 answers passed (53%, 32–73%); "its requests, keys and judge all differed from this run's" | `results/pilot_summary.md` (counts only: runs, answers and passes per shop, date 18 November 2026, hashes of the pilot prompt, model and keys, the note that requests, keys and judge differ). The pilot's run files, requests and keys are **not** in the package. The summary also states that GPT-5.5 was run on the same 72 pairs during the pilot work; the paper reports only the Qwen figure | summary **released**; pilot data **withheld** |
| §3.1 [^29], [^30] | saved catalogues, "every bathroom product page" | withheld (retailers' content); `hashes/records_sha256.txt`, `hashes/raw_pages_sha256.txt`, `hashes/index_sha256.txt`; counts in `setup/shops.csv` | **withheld** |
| §6 line "All figures ... frozen scored run" | `results/scored_v2/report.md` | `results/report.md` (hash on the first line of `protocol/FROZEN.txt`) | **released** |
| §6 agent-attributable failures, [^33] | `ERRATA.md` items 3 and 6, `section_c_corrected.md` | `results/ERRATA.md`, `results/section_c_corrected.md` and `.csv` | **released** |
| §6 sensitivity | `sensitivity_round3.md` | `results/sensitivity_round3.md` and `.csv`, `results/owner_overrides_round3.csv` | **released** |
| [^32] | `post_freeze_checks/` (search effort) | `results/post_freeze_checks/search_effort/` | **released** |
| [^37] | `post_freeze_checks/` (judge quotes not found) | `results/post_freeze_checks/quote_recount/quote_recount.md` (19 flagged, 9 found after normalising, 5 already in "label: value" form, 5 left) and `composite_rows.csv`. `quote_events.csv` (every quote) is **withheld** | **released** (summary); events **withheld** |
| [^35] | `replay_fix/PROTOCOL_v4.md` | `protocol/replay_fix/PROTOCOL_v4.md` (and v2, v3, with their hashes), `protocol/replay_fix/step2b_v2_pairs.md`, `results/naming_test/naming_test_pairs.csv` | **released** |
| §8 (page explanation untested) | `results/scored_v2/page_repair_checks/`; "the protocol and both checks are in the repository" | `protocol/page_repair/` (protocol draft and `checks/`: strip eligibility, noise, index rebuild, 51 vs 48, repair pool, local matches, typed candidates). `strip_review.md` and `.csv` (page text of the 20 candidate pages) are **withheld** | **released**; strip review **withheld** |
| §8 "the 15% line the runbook set" (also §6) | the runbook (25 September 2026), kill criteria | `protocol/runbook_kill_criteria_excerpt.md`: the two kill-criteria rows the paper relies on (agent-attributable failures above [15]%, judge–human agreement below [0.7]), verbatim, with the note that the bracketed values were placeholders never formally closed. The rest of the runbook is **not released**. `protocol/study_protocol_v0.2_draft.md` lists the same placeholders as open decisions | excerpt **released**; rest of runbook **withheld** |
| §9 "Data" | protocol, frozen report, `ERRATA.md`, analysis outputs, every case quoted, hashes | `protocol/`, `results/report.md`, `results/ERRATA.md`, `results/`, `evidence/`, `hashes/` | **released** |
| Throughout | tag `scored_v2_final`, commit ids | the private repository; the public check is `protocol/FROZEN.txt` and `hashes/` | hashes **released** |

## 3. The case URLs

Every product URL the paper links on a shop (12 of them) appears on an evidence card. The OBI Geberit Sigma8 URL of finding 5 is `https://www.obi-italia.it/p/1076777/cassetta-wc-da-incasso-geberit-sigma-in-ceramica` in the paper (§4, finding 5, "a depth in the wrong unit") and on `evidence/F5b.md`; the two strings are identical.

## 4. Paths of the private repository that appear in copied files

The copied frozen files and the scripts name files by their path in the private repository, because they are byte copies and their hashes depend on it. `python analysis/check_package.py` lists them. Where each one is:

| path named in a copied file | here |
|---|---|
| `results/scored_v2/report.md`, `ERRATA.md`, `sensitivity_round3.*`, `section_c_corrected.*`, `owner_*.csv` | `results/` (same file name) |
| `results/scored_v2/failure_classification/` | `results/failure_classification/` (frozen-basis files only) |
| `results/scored_v2/post_freeze_checks/` | `results/post_freeze_checks/` |
| `results/scored_v2/page_repair_checks/` | `protocol/page_repair/checks/` |
| `results/scored_v2/FROZEN.txt`, `FROZEN_ADDENDUM.txt` | `protocol/` and `hashes/` |
| `results/scored_v2/final_judged.csv`, `judged_*`, `qwen_*`, `gpt_*`, `*_checked.csv`, `owner_audit_sheet.csv` | withheld; hashes in `protocol/FROZEN.txt` (reduced versions: `results/per_run.csv`, `results/handoff/`, `results/judge_audit_sheet_reduced.csv`) |
| `results/scored_v2/evidence_pack/`, `failure_analysis.*` | withheld; `hashes/post_freeze_withheld_sha256.txt` |
| `replay_fix/PROTOCOL_v*.md`, `step1_2a_summary.md` | `protocol/replay_fix/` |
| `answer_keys_v2/` | `setup/keys/` (16 of 60); `hashes/keys_sha256.txt` |
| `intents_scored_v2/` | withheld (requests, applicability, filters, stability sample); reduced: `setup/applicability_reduced.csv`, `setup/stability_sample.csv`; `hashes/requests.csv` |
| `harness/prompts/` | `setup/prompts/` |
| `harness/records/`, `harness/raw/`, `harness/index/`, `harness/traces/` | withheld; `hashes/` |
| `harness/` code, `harness/scaleup.yaml` | withheld (on request) |
| `analysis/*.py` of the private repository | `analysis/repo_scripts/` |
| `__OUTPUT-DOCS/`, `specs/`, `STUDY_*.md`, `page_repair_study/` | the author's working notes and the page-repair draft: not released, except the page-repair protocol (`protocol/page_repair/page-repair_test-protocol.md`) |

## 5. Paper numbers: status of the check on the final export

`results/paper_numbers.csv` (324 rows), run on the export dated Dec 17, 2026: 287 match, 37 not recomputable, **0 differ**. The three rows that differed on the earlier export (the date line, "42 of 48" and the "after the owner review" label) no longer occur in the paper. The rows added or changed for the final text:

| paper line | written | recomputed from |
|---|---|---|
| 3 | "Dec 17, 2026" (date line) | git log of the work the paper cites, which is not later than the date |
| 85 | pilot: "18 requests at 4 shops", "10 of 19", "(32–73%)", "53%" | `results/pilot_summary.md` |
| 293 | "1,342 of Dwelli's 6,595", "1,334 of them" | `evidence/S1_dwelli_price_zero.md` |
| 294 | "54 Deghi pages", "neither on all 54", "both on 53" | `evidence/S2_deghi_javascript.md` |

Rows marked "not recomputable" are inputs that are withheld, external citations and planned figures; none of them is counted as a match.

`results/recompute_report.md` (the other check, `analysis/recompute_headlines.py`) has 0 differences and 6 rows marked not recomputable.
