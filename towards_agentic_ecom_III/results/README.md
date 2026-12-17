# Results: what each file is

"copy" = byte-identical to the frozen or post-freeze file of the private repository. "reduced" = built by a script of `analysis/` from the frozen file, columns dropped, no value edited.

| file | kind | from | what was left out |
|---|---|---|---|
| `report.md` | copy | `results/scored_v2/report.md` (hash in `protocol/FROZEN.txt`) | nothing |
| `ERRATA.md` | copy | `results/scored_v2/ERRATA.md` (post-freeze, not in FROZEN.txt) | nothing |
| `per_run.csv` | reduced | `final_judged.csv`, `filter_audit.csv`, the run files, `owner_overrides_round3.csv`, `failure_classification_frozen.csv` (`analysis/build_per_run.py`; columns described in the script header) | request text, key text, answer text, page text, judge quotes and reasons, URLs |
| `pilot_summary.md` | built | `analysis/build_smaller_facts.py` (needs the pilot's run files, not released) | counts only: runs, answers and passes per shop; no request, answer text or key |
| `paper_numbers.csv` | built | `analysis/paper_numbers.py` (needs the private repository) | withheld inputs are cited by path, not shown; on the final export of 17 December 2026: 287 match, 37 not recomputable, 0 differ (`FOOTNOTE_MAP.md`, section 5) |
| `recompute_report.md` | built | `analysis/recompute_headlines.py` | |
| `failure_classification/failure_classification_frozen_reduced.csv` | reduced | `failure_classification_frozen.csv` | queries, evidence, free-text descriptions, titles |
| `failure_classification/` (the rest) | copy; `README.md` has a release note added at the top saying which files it names are withheld | the same folder of the repository | `failure_classification.csv` (round-3 view with evidence text), `spot_check_20_rows.md`, `confirmations.md` (page and request text) |
| `sensitivity_round3.*`, `section_c_corrected.*` | copy | `results/scored_v2/` | |
| `owner_marks.csv`, `owner_overrides.csv`, `owner_overrides_round3.csv` | copy | `results/scored_v2/` | |
| `owner_review_round2_reduced.csv` | reduced | `owner_review_round2.csv` | request text, key rule, reason |
| `judge_audit_sheet_reduced.csv` | reduced | `owner_audit_sheet.csv` (47 rows) | request text, answer title, judge detail and reason, owner notes; judge quote cut at 160 characters |
| `naming_test/naming_test_pairs.csv` | reduced | `replay_fix/step2b_v2/step2b_v2_pairs.csv` | the products chosen in each draw |
| `handoff/handoff_checked_reduced.csv` | reduced | the `*_checked.csv` run files, rows with a page opened | live prices, live titles, notes, URLs; only the check fields; pages keyed by a hash of the URL |
| `post_freeze_checks/` | copy (README with a release note added at the top, search effort, quote recount md and composite rows, README) and reduced (`request_4298/verdicts.csv` is a copy of the frozen check's csv) | `results/scored_v2/post_freeze_checks/` | `request_4298.md` (request text), `quote_events.csv` (every quote) |
| `spend/spend_log_experiment_window.csv` | reduced | `results/llm_usage.jsonl` from 10 December 12:00 (`EXPERIMENT_START`) | calls before the experiment window (development) |
