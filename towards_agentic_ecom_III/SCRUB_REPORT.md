# Scrub report (17 December 2026)

Run with `analysis/scrub_check.py` over every text file of the package before the commit, then read by hand. Every hit and what was done.

| check | hits | treatment |
|---|---|---|
| API keys, tokens, `.env` contents | 0 | none needed |
| absolute local paths, home directories | 0 | none needed (the copied reports and scripts contain none) |
| user names | 1 (17 Dec 11:45), then 0 | the page-repair protocol draft has the author's byline on line 3; first removed in the copy. **Update, 17 December, afternoon:** the author is named by decision, so the byline is restored (byte copy), and "Federico Caria" is in `LICENSE`, `CITATION.cff` and the header of `protocol/study_protocol_v0.2_draft.md`. The scrub now accepts exactly that name and still flags any other user name, machine name or home directory (0 found). |
| e-mail addresses | 0 | the commit metadata of the repository carries the local git author; no file of the package does |
| forum user names, "posted by" markers | 0 | none needed |
| original post text (7 consecutive words of a request) | see below | |
| full page HTML | 143 fragments in one file | `strip_review.md` (the 20-card strip review pack) holds saved-page HTML and description text: **withheld**. The 2 other matches are prose or code that mention a tag (`crawl_report.md` names `<script type=...>` in a sentence; `build_evidence.py` holds a regex), not page content. |
| page descriptions beyond quoted lines (10 consecutive words) | see below | |
| live-site check beyond the checked fields | 0 | the handoff table keeps only the check fields (same product, engine, saved and live availability class, price and availability flags); live prices, live titles, URLs and notes are dropped |
| very long lines | 0 after the removals | |

**Request text.** Hits and treatment:

* `protocol/page_repair/checks/strip_review.md` (51) and `protocol/replay_fix/retrieved_not_opened.md` (11): **withheld**. Their hashes are in `FROZEN.txt` or can be had on request; the counts they support are in the other check reports.
* `setup/prompts/answer_key_thresholds_v1.txt` has an example sentence from a post (7 words): **withheld**; the rule it feeds is in `setup/threshold_rule.md`.
* The cards `F1a` and `F4b` first carried the buyer's words that the paper quotes: **removed** from the cards and from the script (the paper quotes them; the cards do not repeat them).
* `setup/keys/` (2 of the 16 released keys share a run of 7 words with their request, because a key rule restates the request's wording): kept, since the owner's decision releases the keys of the requests quoted in the paper.
* `results/report.md` line 90 quotes a key rule that restates 7 words of a request: the report is frozen and released unchanged (hash in `FROZEN.txt`).

**Page text.** The remaining matches against saved descriptions are product titles or the quoted lines themselves, kept on purpose:

* the quoted lines on `evidence/F1b.md`, `F2a.md`, `F2b.md`, `F4b.md`, `F7a.md`, `F7d.md` (a title or a spec line the paper quotes) and in `analysis/build_evidence.py` (where the same lines are the cases);
* product titles and short quotes in `results/judge_audit_sheet_reduced.csv` (judge quotes cut at 160 characters), `results/post_freeze_checks/request_4298/verdicts.csv` and `quote_recount/quote_recount.md` (frozen check outputs, short quotes), `results/ERRATA.md` (the "Misura" line the paper quotes), `protocol/page_repair/checks/{candidates_typed,matches,repair_pool_frozen}.md` and `protocol/replay_fix/step1_2a_summary.md` (product titles that identify catalogue items).

Not scanned for, by decision: the retailers' names, kept as the owner decided.

## Update of 17 December (afternoon)

Files added or changed, scanned the same way (`analysis/scrub_check.py`, 168 text files):

* `protocol/study_protocol_v0.2_draft.md`, `protocol/README.md`, `CITATION.cff`, `FOOTNOTE_MAP.md`: no key, path, e-mail, post text or page HTML. The protocol carries the author's name in its header and external links (citations); no `claude.ai` or other private URL.
* `analysis/paper_numbers.py` and `results/paper_numbers.csv` (the author's check of the paper, added to the package on request of the memo of 17 December): no absolute path, key or e-mail. One hit: line 368 of the script holds the "magari con vasca spostata ..." sentence, seven or more words of a buyer's post. It is the sentence the paper itself quotes in finding 4 (the script checks the paper's text against the record), so it is already public in the paper; it is **kept and flagged**. The earlier card text that repeated it was removed (see above). The script and the CSV name paths of the private repository (relative paths such as `harness/records/...`, `intents_scored_v2/...`) and say "withheld" where the input is not released; the CSV shows request text only as the paper's own snippets and regex patterns of at most a few words.
* `results/failure_classification/README.md` and `results/post_freeze_checks/README.md`: release notes added at the top (no new content from withheld files).
* `hashes/post_freeze_withheld_sha256.txt`: hashes only.
* Self-hits of `SCRUB_REPORT.md` (it names `.env` and `<script>` in prose) and of `analysis/build_evidence.py` (a regex) are not findings.

## Update of 17 December (second update)

* `evidence/F4b.md` again carries the buyer's words that the paper quotes in finding 4 (the "magari con vasca spostata ..." sentence), by the owner's decision, so the card matches the paper. The scrub flags it (a run of 7 words of a request); **kept and flagged**. The same fragment is in `analysis/paper_numbers.py` and `analysis/build_evidence.py`.
* `evidence/S1_dwelli_price_zero.md`, `evidence/S2_deghi_javascript.md`, `results/pilot_summary.md`: counts, true/false values and shop URLs only. No record, no HTML, no request or answer text, no price. The S2 table lists 54 Deghi product URLs (the retailer's own page addresses); each is a URL the crawl saved.
