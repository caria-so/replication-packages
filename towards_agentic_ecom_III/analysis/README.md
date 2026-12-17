# Analysis scripts

Two kinds of script.

**Run from this release alone (standard library only), from the root of this package:**

| script | reads | writes |
|---|---|---|
| `recompute_headlines.py` | `results/per_run.csv`, `results/failure_classification/*_reduced.csv`, `results/section_c_corrected.csv`, `results/owner_*.csv`, `results/handoff/`, `results/naming_test/`, `results/judge_audit_sheet_reduced.csv`, `results/spend/`, `results/post_freeze_checks/search_effort/summary.csv`, `setup/shops.csv` | `results/recompute_report.md`; exit code 1 if a paper number differs |
| `check_package.py` | every `.md` file of this folder | nothing; lists broken relative links and mentions of private-repository paths; exit code 1 if a link leaves the folder |
| `make_figures.py` | `results/per_run.csv`, `results/section_c_corrected.csv`, `results/naming_test/` | `figures/*.csv`, `figures/*.svg` |

**Built the released files from the frozen inputs. They need inputs that are withheld, so they run only in the private repository** (they are published so the reduction can be read; every output they wrote is in this release, and the withheld inputs are hashed in `hashes/`):

| script | frozen inputs it reads | withheld inputs among them | writes |
|---|---|---|---|
| `build_per_run.py` | `results/scored_v2/final_judged.csv`, `filter_audit.csv`, run files, `owner_overrides_round3.csv`, `failure_classification_frozen.csv` | run files (request and page text in `message`, `claims`, `constraints`), request ids list | `results/per_run.csv`, `results/failure_classification/failure_classification_frozen_reduced.csv` |
| `build_setup_and_results.py` | prompts, answer keys, saved catalogue records, crawl report, run files, judge audit sheet, `llm_usage.jsonl`, `replay_fix/step2b_v2/` | keys (44 of 60), records, run files, audit sheet columns with request text, `harness/` code objects (tool schemas) | `setup/`, `protocol/`, most of `results/` |
| `build_smaller_facts.py` | saved Dwelli records and pages, saved Deghi pages (plain and rendered copies), `results/scored_v1.csv` and `results/scored_final_per_pair.csv` of the pilot | all of it (records, pages, pilot files) | `evidence/S1_dwelli_price_zero.md`, `evidence/S2_deghi_javascript.md`, `results/pilot_summary.md` (counts and true/false only) |
| `build_evidence.py` | saved records and pages, run files, judge files, agent traces, request text | all of it (records, pages, traces, requests) | `evidence/*.md` (quoted lines only) |
| `paper_numbers.py` | the paper's text (an export of it, argument 1), `results/*.csv` of this release, and the private repository (requests, saved records, run files, git history, the author's notes) | requests, saved records, run files, notes outside the release | `results/paper_numbers.csv` |
| `hash_withheld.py` | every withheld file | all of it | `hashes/*` |
| `repo_scripts/*` | the original analysis scripts of the study, byte copies, in the order they were used | they import `harness/` (withheld) and read withheld inputs | `results/failure_classification/`, `results/post_freeze_checks/`, `results/sensitivity_round3.*`, `results/section_c_corrected.*`, `protocol/page_repair/checks/` |
| `from_harness/*` | `scored_v2_analysis.py` (builds `report.md` from the judged files) and `wilson.py` (the interval) | judged files with page quotes | `results/report.md` |

Not released: `evidence_pack.py` and the evidence pack itself (full cards with request text and page text), `check_*` outputs that embed request text (`request_4298.md`), the harness (agent loop, tools, index, crawl, judge runner).

Where the run is private: see `../README.md` for how to ask for the withheld material.
