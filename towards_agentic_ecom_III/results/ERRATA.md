# Errata for results/scored_v2/report.md (tag scored_v2_final)

`report.md` is frozen (sha256 in `FROZEN.txt`) and is not edited. Corrections and clarifications are listed here, dated, and do not change any number in the report.

## 1. Section 9, table (a): the "missed opportunities" column is empty

The header of the table in section 9, kill criterion (a), has 8 columns:

`model | answer_fail | decline_wrong | answer_on_non_applicable | failures / 480 runs | with filter-miss adjustment (5%, 1-24%) | missed opportunities: answerable pairs without an answer_pass | above 15%?`

Each data row has 7 cells: the "missed opportunities" cell is missing, and the text of the "above 15%?" cell sits under that column.

The value can be derived from section 1 (task success on the 92 answerable pairs), as answerable pairs minus pairs where the model's own run is an `answer_pass`:

| model | derivation | value (Wilson 95% interval) |
|---|---|---|
| GPT-5.5 (draw 0) | 92 - 58 | **34/92 (37%) [28-47%]** |
| Qwen2.5-32B | 92 - 38 | 54/92 (59%) [48-68%] |

The interval of a complement is the mirror of the interval of the original rate (58/92: 53-72%; 38/92: 32-52%), so no new computation enters. These two values are derived, not read from the report. See item 2 for the effect of the answers that were not judged.

Dated: 11 December 2026. Source of the inputs: `report.md` section 1.

## 2. Answers with two products in the single `product_id` field were not judged

Found on 11 December 2026 while reconciling the 93 GPT-5.5 answer rows in the `*_checked.csv` files with the 92 answers in section 6. No model call was made; nothing here changes `report.md`.

**What happened.** The answer schema (`harness/agent.py`, prompt v3) has one `product_id`. On requests that ask for two items, 7 GPT-5.5 (draw 0) answers and 1 Qwen answer put two ids in that field, joined by `; ` (for example `890bf8b41326; 268128c4e4cc` in the IKEA trace of `3a5c`). `fill_from_record` found no record for that string, set `id_unknown = y` and left `answer_url` empty. `harness/judge_v2_run.py` (line 177) then scores an answer whose url is not in the shop's records as `answer_unverifiable`, `how = "answer url not in the shop's records"`, without a judge call. These 8 answers are not judged; they are counted as unverifiable in section 6.

| model | shop | request | what was asked for | answerable pair in section 1? |
|---|---|---|---|---|
| GPT-5.5 | ikea | `3a5c` | towel holders and toilet-roll holders without drilling | yes (Qwen passed) |
| GPT-5.5 | obi | `3a5c` | same | yes (Qwen passed) |
| GPT-5.5 | iperceramica | `1821` | shallow toilet and bidet (sanitari) | yes (judge-named product) |
| GPT-5.5 | inbagno | `3a5c` | same as above | no |
| GPT-5.5 | iperceramica | `3a5c` | same as above | no |
| GPT-5.5 | deghi | `9c02` | shower channels for two showers (75 and 120 cm) | no |
| GPT-5.5 | inbagno | `9c02` | same as above | no |
| Qwen2.5-32B | obi | `9c02` | same as above | no |

All 14 product URLs named in the 7 GPT-5.5 messages are in the shops' saved records, so the ids were not invented; the answers are two-product answers that the one-field schema cannot hold. (I did not check the URLs of the Qwen answer.) These three requests break the protocol's one-product-per-request rule.

**Effect on the report's numbers.** Computed with `harness/scored_v2_analysis.py` (`answerable`, `task_numbers`) on `final_judged.csv` and `filter_audit.csv`; the baseline reproduces section 1: Qwen 38/92, GPT-5.5 58/92.

- Section 6: GPT-5.5 "answer unverifiable" 17/92 contains 7 answers that were not judged (10 judged); Qwen's 27/182 contains 1 (26 judged).
- The 93 against 92: the 93rd answer row is the one answer on a pair where the saved catalogue holds no product of the type (Bagnodistile, `aa6d`), counted in sections 9 and 10, not in the 92. Qwen: 182 + 9 = 191.
- Section 1, GPT-5.5 task success: 3 of the 7 pairs are among the 92, so the figure lies between **58/92 (63%) [53-72%]** and **61/92 (66%) [56-75%]**. If all 7 pairs had passed, the new answerable pairs would enter both sides: 65/96 (68%) [58-76%].
- Section 1, Qwen: its unjudged pair is not among the 92; the figure stays 38/92, or 39/93 (42%) [32-52%] if that answer had passed.
- Item 1 above, GPT-5.5 "answerable pairs without an answer_pass": 34/92 has the same bounds (31 to 34 of 92).
- The 8 unjudged answers have no link, so they are not in the 10 December handoff checks (`*_checked.csv`: 190 of Qwen's 191 answers and 86 of GPT-5.5's 93 have a link).

**Sensitivity: task success without the three two-item requests** (`3a5c`, `9c02`, `1821`). All their pairs at all 8 shops are removed and the answerable set is rebuilt with the report's definition: 22 pairs where the shop sells the type, 10 of them answerable.

| | answerable pairs | Qwen2.5-32B | GPT-5.5 (draw 0) |
|---|---|---|---|
| Task success, all 60 requests (report, section 1) | 92 | 38/92 (41%) [32-52%] | 58/92 (63%) [53-72%] |
| Task success, without the three requests | 82 | 35/82 (43%) [33-53%] | 52/82 (63%) [53-73%] |
| Robustness row, all 60 requests (report, section 1) | 85 (Qwen), 75 (GPT-5.5) | 31/85 (36%) [27-47%] | 42/75 (56%) [45-67%] |
| Robustness row, without the three requests | 77 (Qwen), 66 (GPT-5.5) | 30/77 (39%) [29-50%] | 37/66 (56%) [44-67%] |

Dated: 11 December 2026.

## 3. Four declines scored correct on pairs where a fitting product exists

Found on 11 December 2026 while attributing failures (`analysis/failure_breakdown.py`, output `failure_analysis.md`, outside the frozen report). No model call was made; `report.md` is not edited and its numbers stand as printed. The four runs were counted as passing in the report's "decline correct" and "right outcome" figures although the report's own answerable-pair set (section 1) contains their pair:

| model | shop | request | scored as | fitting product | evidence that it fits | what went wrong in the scoring |
|---|---|---|---|---|---|---|
| Qwen2.5-32B | obi | `44cb` (vanity unit for a small bathroom) | `decline_correct` (6-call decline judge) | [Mobile bagno base lavabo sospeso Ver Alxa 35x90x9 cm rovere](https://www.obi-italia.it/p/5930755/mobile-bagno-base-lavabo-sospeso-ver-alxa-35x90x9-cm-rovere) | `answer_pass` of GPT-5.5 draw 0, all four rules pass ("Larghezza: 90,0 cm", "Profondità: 9,0 cm", "PREZZO: 349.0 EUR") | the filter listed the product (rank 2 of 16 hits), the decline judge said no candidate had the depth, and the answer judge passed the same page: judge inconsistency |
| Qwen2.5-32B | jobagno | `1d5e` (cistern and wall-hung fixtures in an insulating counter-wall, installation height 1200 mm) | `decline_correct` (6-call decline judge) | [Modulo di installazione per WC sospesi Prosys 150](https://jo-bagno.it/accessori-di-montaggio-sanitari/modulo-di-installazione-per-sanitari-sospesi-e-pareti-in-cartongesso-prosys-150.html) | `answer_pass` of GPT-5.5 draw 0 ("altezza installazione 820 mm", "Compatibile con tutti i vasi sospesi") | the filter returned 35 hits but not this module, so the decline judge never saw it: filter miss on a hit-decline |
| GPT-5.5 (draw 0) | iperceramica | `583f` (wall-mounted bronze taps for basin, bidet and bath) | `decline_correct_filter` | [Miscelatore per vasca con kit doccia Epoque bronzo](https://www.iperceramica.it/it/ita/catalogo/miscelatore-per-vasca-con-kit-doccia-epoque-bronzo) | `answer_pass` of Qwen ("UTILIZZO: Vasca", "COLORE: Bronzo") | the filter returned no hit for the pair: filter miss |
| GPT-5.5 (draw 0) | jobagno | `bfb7` (sliding niche door for 137 cm, very low tray) | `decline_correct_filter` | [FPSC57](https://jo-bagno.it/box-doccia-a-nicchia-scorrevoli/box-doccia-nicchia-porta-scorrevole-due-ante-centralifpsc57.html) | the filter audit's one find (section 12); doubtful (140 cm door against a 136-138 cm key, via a compensation profile) | the filter returned no hit for the pair: filter miss (already counted in the audit's 1 of 20) |

**Effect if the four runs are counted as wrong declines** (Wilson 95% intervals):

| model | wrong declines, report | wrong declines, with the 4 | kill (a) failures, report | kill (a) failures, with the 4 | above 15%? |
|---|---|---|---|---|---|
| Qwen2.5-32B | 27/225 (12%) [8-17%] | 29/225 (13%) [9-18%] | 153/480 (32%) [28-36%] | 155/480 (32%) [28-37%] | yes, as before |
| GPT-5.5 (draw 0) | 18/315 (6%) [4-9%] | 20/315 (6%) [4-10%] | 36/480 (8%) [5-10%] | 38/480 (8%) [6-11%] | no, as before |

Each model has two of the four runs. Neither kill-criterion conclusion changes. The two GPT-5.5 runs are filter misses among its 154 no-hit declines (1.3%); the report's filter-miss adjustment (section 8, 5% and 1-24%) already estimates such misses, so adding them to the adjusted range would count them twice. The "right outcome" figures (section 6: Qwen 212/407, GPT-5.5 312/407) fall by 2 each if the four runs are not counted as right (210/407 and 310/407); the task-success headline is not affected.

## 4. Attribution of non-passing outcomes (failure_analysis.md): the first-broken-link rule

`failure_analysis.md` section a attributes every non-passing run to the first broken link (instrument, agent, "page does not state it", unclassified). The first version of that table sent every unverifiable answer or decline to the retailer class. The rule was changed the same day: an unverifiable answer or decline on a pair where a fitting product exists goes to the agent (the agent had a fitting product available and did not deliver a verified one). The first split is kept in the file as a note (Qwen 1 / 153 / 50 and GPT-5.5 7 / 36 / 53 of 204 and 96 non-passing runs; instrument / agent / retailer). The class that was called "retailer" is now called "page does not state it": the pages are the ones the agents chose, so it is not a score of the retailers. `report.md` has no attribution section and is not affected.

Dated: 11 December 2026.

## 5. Owner round 3: review of the 15 "opened, not chosen" rows (post-freeze overrides)

On 11 December 2026 the owner read the 15 rows of `opened_not_chosen.csv` (14 GPT-5.5, 1 Qwen) and decided the cases below. The decisions are in `owner_overrides_round3.csv` (11 outcome changes, one sensitivity exclusion; the file records the frozen outcome and the script checks it before applying). **They are not applied to `final_judged.csv` or `report.md`: the main tables stay as frozen.** `analysis/round3_sensitivity.py` applies them to an in-memory copy and writes `sensitivity_round3.md` and `sensitivity_round3.csv`. No model call was made.

| request | shop | models | frozen outcome | owner decision | reason |
|---|---|---|---|---|---|
| `00dd` (mixer for a countertop basin) | Dwelli | Qwen, GPT-5.5 d0 | decline_wrong | decline_unverifiable | the Bongio Gio3 81720 page states "Altezza: 30 cm", the overall height; the same ruling as Deghi's Mamba (report section 5) |
| `6eb1` (cover for the Cesame Aretusina) | InBagno, OBI | Qwen, GPT-5.5 d0 | decline_wrong | decline_correct | Aretusina is a different product from Aretusa; the key requires declared Aretusina compatibility |
| `645e` (corner shower enclosure 80 x 120, door on the short side) | Jo-Bagno | GPT-5.5 d1, d2 | answer_pass | answer_fail | no 80 x 120 build of the SWING enclosure exists (option list below) |
| `ee0f` (70 x 100 enclosure, 70 fixed side, door of about 70-80) | Jo-Bagno | Qwen | answer_pass | answer_fail | no 70 x 100 build with a 70 fixed side and a door of about 70-80 (same option list) |
| `1d5e` (cistern in an insulating counter-wall) | OBI | Qwen | decline_wrong | decline_unverifiable | the judge assumed a compatibility that the key requires the page to state |
| `583f` (taps for basin, bidet and bath) | OBI | GPT-5.5 d0 | decline_wrong | decline_unverifiable | "a muro" (wall-mounted) is not stated |
| `583f` | all shops | - | - | added to the sensitivity exclusion | a multi-item request, like `3a5c`, `9c02` and `1821` |

**The option list (items `645e` and `ee0f`).** The owner's option list was not attached to the instruction; the saved page holds it, and I quote it from there. The page is [Box Doccia angolare con lato fisso e porta battente lato muro SWING](https://jo-bagno.it/box-doccia-angolari-fisso-battente/box-doccia-angolare-con-lato-fisso-e-porta-battente-lato-muro-swing.html) (record `1b9b9d4d7c79`, the page of all three answers). In the saved HTML (`harness/raw/jobagno_s2/1b9b9d4d7c79.html`, sha256 `eabe10683d7e0cd7a29bd6104673281c2a5e118607bcdd65c9e514ac56ef46ff`; `harness/raw/` is not in git) the option selectors read:

- "Lato Box A" (the door side): 65 x h200, 70 x h200, 75 x h200, 80 x h200, 85 x h200, 90 x h200.
- "Lato Fisso A" (the fixed side): 70 x h200, 80 x h200, 90 x h200, 100 x h200.
- "Profilo Di Allungamento": Escluso, or TPA10 Incluso [+ 2,5 cm].

The door is at most 90 and the fixed side at most 100 (the page's description line says "Misure: 65/70/75/80/85/90 X H 200"). The judge had read a specification line "Misura: da 100/120/130/140/150/160/170 cm H200 8 mm" on the same page as a size of the fixed side. If the owner's list differs from the saved page, the owner's list governs and this item should be corrected.

**Effect.** Frozen stage = `final_judged.csv` as in the report. Round 3 = the 11 overrides. Without the 4 multi-item requests (`3a5c`, `9c02`, `1821`, `583f` at all 8 shops, 32 pairs) = round 3 and the answerable set rebuilt with the report's definition. The frozen column reproduces section 1 and section 9 of the report (the script asserts it), and the three-request sensitivity of item 2.

| | Qwen2.5-32B frozen | round 3 | round 3, without the 4 | GPT-5.5 (draw 0) frozen | round 3 | round 3, without the 4 |
|---|---|---|---|---|---|---|
| Answerable pairs | 92 | 85 | 72 | 92 | 85 | 72 |
| Task success | 38/92 (41%) [32-52%] | 37/85 (44%) [33-54%] | 32/72 (44%) [34-56%] | 58/92 (63%) [53-72%] | 58/85 (68%) [58-77%] | 51/72 (71%) [59-80%] |
| Robustness row | 31/85 (36%) [27-47%] | 31/79 (39%) [29-50%] | 29/69 (42%) [31-54%] | 42/75 (56%) [45-67%] | 42/69 (61%) [49-72%] | 36/57 (63%) [50-74%] |
| Wrong declines | 27/225 (12%) [8-17%] | 23/225 (10%) [7-15%] | 17/214 (8%) [5-12%] | 18/315 (6%) [4-9%] | 14/315 (4%) [3-7%] | 12/300 (4%) [2-7%] |
| Kill (a) failures | 153/480 (32%) [28-36%] | 150/480 (31%) [27-36%] | 134/448 (30%) [26-34%] | 36/480 (8%) [5-10%] | 32/480 (7%) [5-9%] | 30/448 (7%) [5-9%] |
| Kill (a), filter-miss adjustment 5% / 24% | 33.1% / 37.5% | 32.4% / 36.9% | 31.1% / 35.7% | 9.1% / 15.2% | 8.3% / 14.4% | 8.3% / 14.4% |

Seven pairs leave the answerable set (Dwelli `00dd`, InBagno `6eb1`, OBI `6eb1`, Jo-Bagno `645e`, Jo-Bagno `ee0f`, OBI `1d5e`, OBI `583f`); both models lose the same 7. Qwen's task success loses one pass (Jo-Bagno `ee0f`); GPT-5.5's passes are unchanged, so its rate rises because the denominator shrinks. Four wrong declines go from each model. The kill (a) conclusions do not change: Qwen stays above 15% at every point and across the adjustment; GPT-5.5 stays below 15% at the point estimate, and its adjusted upper bound moves from 15.2% to 14.4%, below the 15% line. The report's wording ("reaches 15.2% only at the upper bound") describes the frozen run and is not edited. The task-success gap between the models stays (robustness row, frozen 56% against 36%, round 3 61% against 39%), and the intervals still overlap there.

**Failure analysis, section c recomputed** (answerable pairs without the model's own pass; `sensitivity_round3.md` section 3). Counts, with classes never retrieved / retrieved, not opened / opened, not chosen / chosen, not passing:

| model | frozen | round 3 | round 3, without the 4 |
|---|---|---|---|
| Qwen2.5-32B | 54: 47 / 6 / 1 / 0 | 48: 42 / 6 / 0 / 0 | 40: 34 / 6 / 0 / 0 |
| GPT-5.5 (draw 0) | 34: 17 / 1 / 14 / 2 | 27: 17 / 1 / 7 / 2 | 21: 14 / 0 / 5 / 2 |

Qwen's single "opened, not chosen" case disappears (it was Dwelli `00dd`). GPT-5.5's 14 become 7, and 5 once the two multi-item pairs that remain in the class (`1821`, `583f`) are excluded. The remaining 5 are InBagno `9bf4`, Iperceramica `945c` and `bfb7`, Jo-Bagno `bfb7` and OBI `da7b`; two of them (the `bfb7` doors) are the owner's doubtful passes.

**How many of the 15 rows were judge errors.** 8 of the 15 rows rest on a verdict the owner overturned (the fitting product that put the row in the class is no longer a known fitting product): 7 distinct pairs (Dwelli `00dd` counts for two rows, the Qwen and the GPT-5.5 runs). This matches the owner's count of 7-8. It is a count over a **targeted sample**: the 15 rows are the pairs where the model and the judge disagreed, chosen because of the disagreement, so it is **not a judge error rate**. The judge's agreement with the owner on the 30 random rows (28 of 30) is the report's measure. The other 7 rows keep their fitting product, which does not mean the owner confirmed it: they were not ruled on, apart from the `583f` exclusion and the `bfb7` pass already marked physically doubtful.

Dated: 11 December 2026.

## 6. Traces cut each search result at 2,048 bytes; section c's "never retrieved" was read from the parseable part only (post-freeze)

Found on 12 December 2026 while replaying the logged searches for the replay-and-fix test (`replay_fix/`). No API call was made; every frozen file, `failure_breakdown.py` and `round3_sensitivity.py` are unchanged.

**What happened.** `harness/agent.py` writes each tool result into the trace cut to 2,048 bytes (`TRACE_RESULT_BYTES`). A `search` result with k = 10 is about 3,200 bytes, so it is cut after about 6 hits and is no longer valid JSON. `failure_breakdown.trace_view` (used by `failure_analysis.md` section c, by `analysis/round3_sensitivity.py` and by `opened_not_chosen.csv`) skips every result it cannot parse. The set of products an agent *saw* was therefore built from the complete results only. GPT-5.5 used k = 10 in 2,772 of 2,920 searches (2,774 of its results are cut); Qwen used k = 5 in 758 of 803 searches, and 65 of its 803 results are cut (45 with k = 10, 20 with k = 5).

**Correction.** `analysis/section_c_replayed.py` rebuilds the full result of every logged search by replaying the logged query with the logged k on the frozen index, and feeds the frozen classification code with the replayed seen set. **The replay matches the log in 3,723 of 3,723 searches** (803 Qwen, 2,920 GPT-5.5): every complete logged result is identical in ids and order, every cut result is a prefix match. The old classification is reproduced by the same script (asserted against `sensitivity_round3.csv`). Output: `section_c_corrected.md`, `.csv`, `section_c_replay_searches.csv`, `section_c_replay_seen.json`.

**Effect, section c** (answerable pairs without the model's own pass; never retrieved / retrieved, not opened / opened, not chosen / chosen, not passing; old -> new):

| model | stage | pairs | never retrieved | retrieved, not opened | opened, not chosen | chosen, not passing |
|---|---|---|---|---|---|---|
| Qwen2.5-32B | frozen | 54 | 47 -> 47 | 6 -> 6 | 1 -> 1 | 0 -> 0 |
| | round 3 | 48 | 42 -> 42 | 6 -> 6 | 0 -> 0 | 0 -> 0 |
| | round 3, without the 4 | 40 | 34 -> 34 | 6 -> 6 | 0 -> 0 | 0 -> 0 |
| GPT-5.5 (draw 0) | frozen | 34 | 17 -> **11** | 1 -> **7** | 14 -> 14 | 2 -> 2 |
| | round 3 | 27 | 17 -> **11** | 1 -> **7** | 7 -> 7 | 2 -> 2 |
| | round 3, without the 4 | 21 | 14 -> **8** | 0 -> **6** | 5 -> 5 | 2 -> 2 |

Six GPT-5.5 pairs move from "never retrieved" to "retrieved, not opened" (Deghi `bfb7`, `d3a7`, `e1f3`; InBagno `41fd`; OBI `9bf4`, `dd4c`); no other pair changes class, for either model. The "opened" side is read from `get_product` arguments and is not affected. The other numbers of `report.md`, `failure_analysis.md` (sections a, b) and `sensitivity_round3.md` (sections 1, 2, 4) do not use the seen set and stand. Section c of `failure_analysis.md` and section 3 of `sensitivity_round3.md` carry the old GPT-5.5 counts; the post (`STUDY_FINAL.MD`, section c table and the sentences that quote 17 of 27) quotes them too and has not been edited.

Dated: 12 December 2026.
