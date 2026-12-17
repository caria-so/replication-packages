# Recompute report: paper numbers against the released tables

Produced by `analysis/recompute_headlines.py` from `results/per_run.csv` and `results/failure_classification/`. 111 of 117 checks match; 0 differ; 6 not recomputable here.

| paper section | quantity | paper | recomputed | status |
|---|---|---|---|---|
| 3.1 | request-shop pairs | 480 | 480 | match |
| 3.1 | pairs where the shop sells the type | 407 | 407 | match |
| 3.1 | pairs outside the scoring | 73 | 73 | match |
| 3.2 | GPT-5.5 answers/declines on the 407 (declined 315 = right on 315 if it declined all) | 315 | 315 | match |
| Abstract/F1 | answerable pairs | 92 | 92 | match |
| Abstract/F1 | GPT-5.5 task success | 58/92 (63%, 53–72%) | 58/92 (63%, 53–72%) | match |
| Abstract/F1 | Qwen task success | 38/92 (41%, 32–52%) | 38/92 (41%, 32–52%) | match |
| F1 | robustness GPT-5.5 | 42/75 (56%, 45–67%) | 42/75 (56%, 45–67%) | match |
| F1 | robustness Qwen | 31/85 (36%, 27–47%) | 31/85 (36%, 27–47%) | match |
| 6 | Qwen answered | 182 | 182 | match |
| 6 | Qwen answer passes every rule | 38 | 38 | match |
| 6 | Qwen answer fails a rule | 117 | 117 | match |
| 6 | Qwen answer unverifiable | 27 | 27 | match |
| 6 | Qwen declined | 225 | 225 | match |
| 6 | Qwen decline correct (filter + judge) | 174 | 174 | match |
| 6 | Qwen decline wrong | 27 | 27 | match |
| 6 | Qwen decline unverifiable | 24 | 24 | match |
| 6 | GPT-5.5 answered | 92 | 92 | match |
| 6 | GPT-5.5 answer passes every rule | 58 | 58 | match |
| 6 | GPT-5.5 answer fails a rule | 17 | 17 | match |
| 6 | GPT-5.5 answer unverifiable | 17 | 17 | match |
| 6 | GPT-5.5 declined | 315 | 315 | match |
| 6 | GPT-5.5 decline correct (filter + judge) | 254 | 254 | match |
| 6 | GPT-5.5 decline wrong | 18 | 18 | match |
| 6 | GPT-5.5 decline unverifiable | 43 | 43 | match |
| 6 | right outcome GPT-5.5 (312/407) | 312 | 312 | match |
| 6 | right outcome Qwen (212/407) | 212 | 212 | match |
| 6 | a model that declined every pair would be right on (pairs with no known fitting product) | 315 | 315 | match |
| 6 | Qwen agent-attributable failures of 480 | 153 | 153 | match |
| 6/F2 | Qwen answers on the 73 pairs without the type | 9 | 9 | match |
| 6 | GPT-5.5 agent-attributable failures of 480 | 36 | 36 | match |
| 6/F2 | GPT-5.5 answers on the 73 pairs without the type | 1 | 1 | match |
| F2 | Qwen failed answers on pairs with no known fitting product | 95 | 95 | match |
| F2 | ... of which the type rule failed | 66 | 66 | match |
| F3 | Qwen median searches per request | 1 | 1 | match |
| F3 | Qwen runs with a single search | 288 | 288 | match |
| F3 | GPT-5.5 median searches per request | 6 | 6 | match |
| F3 | GPT-5.5 runs with a single search | 37 | 37 | match |
| fn 32 | Qwen quartiles of searches per request | 1 / 1 / 2 | 1 / 1 / 2 | match |
| fn 32 | GPT-5.5 quartiles | 4 / 6 / 8 | 4 / 6 / 8 | match |
| 6 | pairs run three times | 42 | 42 | match |
| 6 | same judged outcome in all three draws | 37/42 (88%, 75–95%) | 37/42 (88%, 75–95%) | match |
| 6 | answerable pairs per shop, smallest and largest | 2 / 18 | 2 / 18 | match |
| 6 | gpt at obi | 5/16 (31%, 14–56%) | 5/16 (31%, 14–56%) | match |
| 6 | gpt at jobagno | 11/15 (73%, 48–89%) | 11/15 (73%, 48–89%) | match |
| 6 | qwen at deghi | 6/18 (33%, 16–56%) | 6/18 (33%, 16–56%) | match |
| 6 | qwen at iperceramica | 8/15 (53%, 30–75%) | 8/15 (53%, 30–75%) | match |
| F7 | runs whose outcome changed because of the re-judge | 68 of 1044 | 68 of 1044 | match |
| 6 | answers that named two products on the first three multi-item requests: GPT-5.5 / Qwen | 7 / 1 | 7 / 1 | match |
| 6 | GPT-5.5's affected pairs that are answerable | 3 | 3 | match |
| 6 | GPT-5.5 task success if those were passes | 61 of 92 (66%, 56–75%) | 61 of 92 (66%, 56–75%) | match |
| 6 review | answerable pairs after review | 85 | 85 | match |
| 6 review | Qwen task success after review | 37/85 | 37/85 | match |
| 6 review | GPT-5.5 task success after review | 58/85 | 58/85 | match |
| 6 review | robustness after review Qwen / GPT-5.5 | 31/79 and 42/69 | 31/79 and 42/69 | match |
| 6 review | agent failures after review Qwen / GPT-5.5 | 150/480 and 32/480 | 150/480 and 32/480 | match |
| 6 review | without the 4 multi-item requests: answerable | 72 | 72 | match |
| 6 review | without multi-item: Qwen / GPT-5.5 success | 32/72 and 51/72 | 32/72 and 51/72 | match |
| 6 review | without multi-item: robustness Qwen / GPT-5.5 | 29/69 and 36/57 | 29/69 and 36/57 | match |
| 6 review | without multi-item: agent failures Qwen / GPT-5.5 | 134/448 and 30/448 | 134/448 and 30/448 | match |
| 5 | failures Qwen / GPT-5.5 | 195 / 95 | 195 / 95 | match |
| 5 | table row: stopped early | 41 / 0 | 41 / 0 | match |
| 5 | table row: different kind of product | 66 / 5 | 66 / 5 | match |
| 5 | table row: right kind when nothing fitted / multi-item / other | 29 / 15 | 29 / 15 | match |
| 5 | table row: rejected a fitting product | 1 / 7 | 1 / 7 | match |
| 5 | table row: ranked below the results looked at | 6 / 12 | 6 / 12 | match |
| 5 | table row: title uses another word | 0 / 3 | 0 / 3 | match |
| 5 | table row: page does not state the fact | 47 / 48 | 47 / 48 | match |
| 5 | table row: undecidable | 5 / 5 | 5 / 5 | match |
| 5 | agent's own doing, Qwen (41+66+29+1) | 137 | 137 | match |
| 5 | page-fact cases with no fitting product known | 65 | 65 | match |
| 5 | different-kind cases with the right family (type word in the answer title) | 31 of 71 | 31 of 71 | match |
| 5 | Qwen A_effort rows with P_wording among alt_cause (paper: 14 of 41) | 14 of 41 | 14 of 41 | match |
| F3 | Qwen asked for 5 results in (share of its searches) | 94% | 94% | match |
| fn 32 | quartiles from the check file, Qwen / GPT-5.5 | 1 / 1 / 2 and 4 / 6 / 8 | 1 / 1 / 2 and 4 / 6 / 8 | match |
| F4 | GPT-5.5: fitting product in its own results in 16 of 27 cases | 16 of 27 | 16 of 27 | match |
| F4 | GPT-5.5: 7 listed not opened, 7 opened and passed over, 2 chosen in a failing form | 7 / 7 / 2 | 7 / 7 / 2 | match |
| F3 | Qwen: never in its search results in 42 of 48 cases | 42 of 48 | 42 of 48 | match |
| 6 review | run outcomes changed by the owner review | 11 | 11 | match |
| 6 review | pairs covered by the overturned verdicts | 7 | 7 | match |
| F7 | random rows marked by the owner | 30 | 30 | match |
| F7 | judge agreed with the owner at first | 24/30 (80%, 63–90%) | 24/30 (80%, 63–90%) | match |
| F7 | judge agreed with the owner after the re-judge | 28/30 (93%, 79–98%) | 28/30 (93%, 79–98%) | match |
| 6 handoff | Qwen: pages checked | 185 | 185 | match |
| 6 handoff | Qwen: opened on the right product | 185 | 185 | match |
| 6 handoff | Qwen: out of stock live, saved as in stock | 2 of 121 | 2 of 121 | match |
| 6 handoff | Qwen: price changed | 1 of 182 | 1 of 182 | match |
| 6 handoff | GPT-5.5: pages checked | 85 | 85 | match |
| 6 handoff | GPT-5.5: opened on the right product | 85 | 85 | match |
| 6 handoff | GPT-5.5: out of stock live, saved as in stock | 0 of 65 | 0 of 65 | match |
| 6 handoff | GPT-5.5: price changed | 0 of 84 | 0 of 84 | match |
| F6 | cases in the test | 11 | 11 | match |
| F6 | helped / both pass / neither / made worse (the helped count of 3 includes the disputed Jo-Bagno 4298) | 3 / 5 / 3 / 0 | 3 / 5 / 3 / 0 | match |
| F6 | Deghi cabin: recommended in 3/3 with the buyer's word, 1/3 without | 3/3 and 1/3 | 3/3 and 1/3 | match |
| F6 | Jo-Bagno module: 2/3 with the buyer's word, 0/3 without | 2/3 and 0/3 | 2/3 and 0/3 | match |
| 2 | GPT-5.5 runs | 97.82 | 97.82 | match |
| 2 | judge | 103.39 | 103.39 | match |
| 2/F6 | naming test (agent and judge, 13 December) | 10.68 | 10.68 | match |
| 2 | whole run at list prices | 211.89 | 211.89 | match |
| 3.1 | saved product records, deghi | 21683 | 21683 | match |
| 3.1 | saved product records, obi | 10396 | 10396 | match |
| 3.1 | saved product records, iperceramica | 7619 | 7619 | match |
| 3.1 | saved product records, inbagno | 7295 | 7295 | match |
| 3.1 | saved product records, dwelli | 6595 | 6595 | match |
| 3.1 | saved product records, jobagno | 2407 | 2407 | match |
| 3.1 | saved product records, ikea | 897 | 897 | match |
| 3.1 | saved product records, bagnodistile | 642 | 642 | match |
| 3.1 | catalogue size ratio, largest to smallest: more than thirty | True | True | match |
| 3.1 | rows on the judge audit sheet | 47 | 47 | match |
| 3.1 | of which random / judge-filter disagreements (10 first-pass + 6 resolved by the re-judge) / audit finding | 30 / 16 / 1 | 30 / 16 / 1 | match |
| 3.1 | opened a product the judge named and still declined or chose another (frozen) | 15 | 15 | match |
| 3.1 | pilot: 10 of 19 answers passed every rule (53%, 32–73%), 18 requests at 4 shops | 10/19 |  | NOT RECOMPUTABLE: the pilot run is not part of this release (earlier data, other shops, other keys); its counts are in results/pilot_summary.md and are checked in results/paper_numbers.csv |
| 3.1 | 20 of 60 requests sealed by a seeded draw; three German translations corrected | 20 of 60 |  | NOT RECOMPUTABLE: the request list and the sealing seed are withheld with the requests (hashes in hashes/) |
| smaller facts | 1,334 of Dwelli's 6,595 pages give a price of 0 in their structured data | 1,334 |  | NOT RECOMPUTABLE: needs the saved catalogue records (withheld, hashes/records_sha256.txt) |
| smaller facts | Deghi shows breadcrumb and specification table only after JavaScript | - |  | NOT RECOMPUTABLE: needs saved pages from two fetch methods (withheld) |
| 5 | the 8 of 15 opened-and-declined cases rested on overturned verdicts | 8 of 15 |  | NOT RECOMPUTABLE: the owner's reading of each case is in results/owner_overrides_round3.csv; the count of 'rested on' is a judgement, not a field |
| 3.1 | recall check miss rates per shop | - |  | NOT RECOMPUTABLE: see setup/shops.csv (copied from the crawl report); the 200 sampled URLs are withheld |
