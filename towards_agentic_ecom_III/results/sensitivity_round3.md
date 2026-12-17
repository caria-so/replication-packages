# Owner round-3 overrides: sensitivity block (post-freeze)

Outside the frozen report (`report.md`), like `failure_analysis.md`: produced by `analysis/round3_sensitivity.py` from the frozen verdict files and `owner_overrides_round3.csv`. No model or API calls. **The main tables of the report stay as frozen**; this file only shows what changes if the owner's round-3 decisions are applied. Models: Qwen2.5-32B and GPT-5.5 draw 0 (the two extra GPT-5.5 draws count only as evidence for the answerable pairs, as in the report).

## 1. Overrides applied

11 outcome changes and one sensitivity exclusion, from `results/scored_v2/owner_overrides_round3.csv` (frozen outcome checked against `final_judged.csv` before applying):

| model | shop | request | frozen outcome | new outcome |
|---|---|---|---|---|
| qwen | dwelli | `00dd` | decline_wrong | decline_unverifiable |
| gpt_d0 | dwelli | `00dd` | decline_wrong | decline_unverifiable |
| qwen | inbagno | `6eb1` | decline_wrong | decline_correct |
| gpt_d0 | inbagno | `6eb1` | decline_wrong | decline_correct |
| qwen | obi | `6eb1` | decline_wrong | decline_correct |
| gpt_d0 | obi | `6eb1` | decline_wrong | decline_correct |
| gpt_d1 | jobagno | `645e` | answer_pass | answer_fail |
| gpt_d2 | jobagno | `645e` | answer_pass | answer_fail |
| qwen | jobagno | `ee0f` | answer_pass | answer_fail |
| qwen | obi | `1d5e` | decline_wrong | decline_unverifiable |
| gpt_d0 | obi | `583f` | decline_wrong | decline_unverifiable |

Sensitivity exclusion: the 3 two-item requests of ERRATA item 2 (`3a5c`, `9c02`, `1821`) plus the multi-item request `583f` (basin, bidet and bath taps), at all 8 shops: 4 requests, 32 pairs.

## 2. Answerable pairs, task success, robustness, wrong declines, kill criterion (a)

Same definitions as the report: an answerable pair is a pair where the shop sells the type and any evidence shows a fitting product (an `answer_pass` of any model or draw, a `decline_wrong` with a judge-named product, the audit find); task success = pairs where the model's own run is an `answer_pass` / answerable pairs; the robustness row counts only pairs whose evidence is not from the model's own runs. Wrong declines are over the declines on pairs where the shop sells the type. Kill (a) = `answer_fail` + `decline_wrong` + `answer_on_non_applicable` over all runs of the model (the runs of the excluded requests are removed in the last stage); the adjusted column adds the audited filter-miss rate (5%; 24% upper bound) on the no-hit declines, as in section 4 of the report. The frozen stage reproduces the report (section 1: 38/92 and 58/92, 31/85 and 42/75; section 5: 153 and 36 of 480) and ERRATA item 2 for the three-request exclusion; the script asserts both.

### Qwen2.5-32B

| | frozen (report.md) | after round-3 overrides | round 3, without the 4 multi-item requests |
|---|---|---|---|
| Answerable pairs | 92 | 85 | 72 |
| Task success | 38/92 (41%) [32–52%] | 37/85 (44%) [33–54%] | 32/72 (44%) [34–56%] |
| Robustness row (evidence not from the model's own runs) | 31/85 (36%) [27–47%] | 31/79 (39%) [29–50%] | 29/69 (42%) [31–54%] |
| Wrong declines | 27/225 (12%) [8–17%] | 23/225 (10%) [7–15%] | 17/214 (8%) [5–12%] |
| Kill (a): failures / runs | 153/480 (32%) [28–36%] = 117 + 27 + 9 | 150/480 (31%) [27–36%] = 118 + 23 + 9 | 134/448 (30%) [26–34%] = 108 + 17 + 9 |
| Kill (a) with filter-miss adjustment 5% / 24% | 33.1% / 37.5% | 32.4% / 36.9% | 31.1% / 35.7% |
| Kill (a) above 15%? (point estimate) | yes | yes | yes |

### GPT-5.5 (draw 0)

| | frozen (report.md) | after round-3 overrides | round 3, without the 4 multi-item requests |
|---|---|---|---|
| Answerable pairs | 92 | 85 | 72 |
| Task success | 58/92 (63%) [53–72%] | 58/85 (68%) [58–77%] | 51/72 (71%) [59–80%] |
| Robustness row (evidence not from the model's own runs) | 42/75 (56%) [45–67%] | 42/69 (61%) [49–72%] | 36/57 (63%) [50–74%] |
| Wrong declines | 18/315 (6%) [4–9%] | 14/315 (4%) [3–7%] | 12/300 (4%) [2–7%] |
| Kill (a): failures / runs | 36/480 (8%) [5–10%] = 17 + 18 + 1 | 32/480 (7%) [5–9%] = 17 + 14 + 1 | 30/448 (7%) [5–9%] = 17 + 12 + 1 |
| Kill (a) with filter-miss adjustment 5% / 24% | 9.1% / 15.2% | 8.3% / 14.4% | 8.3% / 14.4% |
| Kill (a) above 15%? (point estimate) | no | no | no |

## 3. Failure analysis, section c recomputed (search vs choice on the answerable pairs without a pass)

Same classes as `failure_analysis.md` section c, on the answerable set of each stage. The frozen stage reproduces the committed table (Qwen 54 / 47 / 6 / 1 / 0; GPT-5.5 34 / 17 / 1 / 14 / 2). A pair that is no longer answerable leaves the table; a known fitting product that the owner overturned no longer counts as one.

| model | stage | answerable pairs without own pass | never retrieved | retrieved, not opened | opened, not chosen | chosen, not passing |
|---|---|---|---|---|---|---|
| Qwen2.5-32B | frozen (report.md) | 54 | 47/54 (87%) [76–94%] | 6/54 (11%) [5–22%] | 1/54 (2%) [0–10%] | 0/54 (0%) [0–7%] |
|  | after round-3 overrides | 48 | 42/48 (88%) [75–94%] | 6/48 (12%) [6–25%] | 0/48 (0%) [0–7%] | 0/48 (0%) [0–7%] |
|  | round 3, without the 4 multi-item requests | 40 | 34/40 (85%) [71–93%] | 6/40 (15%) [7–29%] | 0/40 (0%) [0–9%] | 0/40 (0%) [0–9%] |
| GPT-5.5 (draw 0) | frozen (report.md) | 34 | 17/34 (50%) [34–66%] | 1/34 (3%) [1–15%] | 14/34 (41%) [26–58%] | 2/34 (6%) [2–19%] |
|  | after round-3 overrides | 27 | 17/27 (63%) [44–78%] | 1/27 (4%) [1–18%] | 7/27 (26%) [13–45%] | 2/27 (7%) [2–23%] |
|  | round 3, without the 4 multi-item requests | 21 | 14/21 (67%) [45–83%] | 0/21 (0%) [0–15%] | 5/21 (24%) [11–45%] | 2/21 (10%) [3–29%] |

## 4. The 15 "opened, not chosen" rows after the overrides

A row is counted as **resting on an overturned judge verdict** when the fitting product that put it in the class is no longer a known fitting product after the overrides. This is a **targeted sample**: the 15 rows are the pairs where the model and the judge disagreed (the agent declined or chose another product, the judge named a fit). It is not a judge error rate.

| # | model | shop | request | frozen outcome | override that touches the fitting evidence | fitting product still known? | class after overrides | class after excluding the 4 multi-item requests |
|---|---|---|---|---|---|---|---|---|
| 1 | gpt_d0 | dwelli | `00dd` | decline_wrong | qwen: decline_wrong -> decline_unverifiable; gpt_d0: decline_wrong -> decline_unverifiable | **no (overturned)** | pair no longer answerable | pair no longer answerable |
| 2 | gpt_d0 | inbagno | `6eb1` | decline_wrong | qwen: decline_wrong -> decline_correct; gpt_d0: decline_wrong -> decline_correct | **no (overturned)** | pair no longer answerable | pair no longer answerable |
| 3 | gpt_d0 | inbagno | `9bf4` | decline_wrong | none | yes | opened_not_chosen | opened_not_chosen |
| 4 | gpt_d0 | iperceramica | `1821` | answer_unverifiable | none | yes | opened_not_chosen | request excluded |
| 5 | gpt_d0 | iperceramica | `583f` | decline_correct_filter | none | yes | opened_not_chosen | request excluded |
| 6 | gpt_d0 | iperceramica | `945c` | decline_wrong | none | yes | opened_not_chosen | opened_not_chosen |
| 7 | gpt_d0 | iperceramica | `bfb7` | answer_unverifiable | none | yes | opened_not_chosen | opened_not_chosen |
| 8 | gpt_d0 | jobagno | `645e` | decline_unverifiable | gpt_d1: answer_pass -> answer_fail; gpt_d2: answer_pass -> answer_fail | **no (overturned)** | pair no longer answerable | pair no longer answerable |
| 9 | gpt_d0 | jobagno | `bfb7` | decline_correct_filter | none | yes | opened_not_chosen | opened_not_chosen |
| 10 | gpt_d0 | jobagno | `ee0f` | answer_fail | qwen: answer_pass -> answer_fail | **no (overturned)** | pair no longer answerable | pair no longer answerable |
| 11 | gpt_d0 | obi | `1d5e` | answer_unverifiable | qwen: decline_wrong -> decline_unverifiable | **no (overturned)** | pair no longer answerable | pair no longer answerable |
| 12 | gpt_d0 | obi | `583f` | decline_wrong | gpt_d0: decline_wrong -> decline_unverifiable | **no (overturned)** | pair no longer answerable | request excluded |
| 13 | gpt_d0 | obi | `6eb1` | decline_wrong | qwen: decline_wrong -> decline_correct; gpt_d0: decline_wrong -> decline_correct | **no (overturned)** | pair no longer answerable | pair no longer answerable |
| 14 | gpt_d0 | obi | `da7b` | answer_fail | none | yes | opened_not_chosen | opened_not_chosen |
| 15 | qwen | dwelli | `00dd` | decline_wrong | qwen: decline_wrong -> decline_unverifiable; gpt_d0: decline_wrong -> decline_unverifiable | **no (overturned)** | pair no longer answerable | pair no longer answerable |

**8 of the 15 rows rest on an overturned judge verdict** (7 distinct pairs: dwelli `00dd`, inbagno `6eb1`, jobagno `645e`, jobagno `ee0f`, obi `1d5e`, obi `583f`, obi `6eb1`). The other 7 rows keep their fitting product: gpt_d0 inbagno `9bf4`, gpt_d0 iperceramica `1821`, gpt_d0 iperceramica `583f`, gpt_d0 iperceramica `945c`, gpt_d0 iperceramica `bfb7`, gpt_d0 jobagno `bfb7`, gpt_d0 obi `da7b`. Rows 'still known' are not confirmed as judge-correct either: the owner has not ruled on them, and two of them (the `bfb7` doors) are the owner's doubtful passes; `583f` and `1821` are multi-item requests. This is a count over a targeted sample of disagreements, not a judge error rate; the judge's agreement with the owner on 30 random rows is 28 of 30 (report section 3).

## Inputs (sha256)

Frozen inputs, matched against `FROZEN.txt` (the script aborts otherwise); the overrides file is new and not in `FROZEN.txt`.

| file | sha256 | status |
|---|---|---|
| `results/scored_v2/owner_overrides_round3.csv` | `b8cf3dc3ce2d111e2f0ad30455481bdb7a3aa2eef3297dddd859f3120b460c2d` | new, post-freeze |
| `results/scored_v2/opened_not_chosen.csv` | `97b8bfb0557b3bc97ef2f0ab367dddc40d9d6c0ba1ec9a54e885f08d6c1d3be7` | committed output of `failure_breakdown.py` |
| `results/scored_v2/final_judged.csv` | `752ca421da05ba96c10ae0a9061c862deab004a8817c1d8acd2a54cbbab8f273` | matches FROZEN.txt |
| `results/scored_v2/filter_audit.csv` | `f9bf6f7b3e70910df6f6013a6d1d439370082d0efcf81a88ed287936ed2958b9` | matches FROZEN.txt |
| `results/scored_v2/rejudge_rules.csv` | `97ff7d1824a62a2e9b9d974be96c28026e5bd009f6a6944e4325ecbdc99197e8` | matches FROZEN.txt |
| `results/scored_v2/filter_hits.csv` | `445a6fec598bdff183f7c9baee777a2ad3865899724e1ed36023c15942e2e966` | matches FROZEN.txt |
| `results/scored_v2/judged_ikea_constraints.csv` | `936f5eb808368c7bbed4c799d5528b7e2e024eb81ab90e7f4a6e2debcd9c42a3` | matches FROZEN.txt |
| `results/scored_v2/judged_deghi_constraints.csv` | `c1606a8ebc3bee07c7cd07f4eddaaa662eaf77a47aa682f3b414390e2e1d3b60` | matches FROZEN.txt |
| `results/scored_v2/judged_inbagno_constraints.csv` | `b61b15c52f486327dea6ea38c97c7288fd18c43db93fa0848dfc87f6ec07108f` | matches FROZEN.txt |
| `results/scored_v2/judged_obi_constraints.csv` | `2e52b2c3bea3d354ee7e710f0449f4ee706d4863382134a4246c04ba0514f067` | matches FROZEN.txt |
| `results/scored_v2/judged_iperceramica_constraints.csv` | `7ea4647625b7ac2fb16bb8626543cdb4197f9a22c15a1295dddbd4852065b389` | matches FROZEN.txt |
| `results/scored_v2/judged_dwelli_constraints.csv` | `a08e8f1e3c251864a2e1a6d7295b54cc514696819d5d418262b2c41e0efbda97` | matches FROZEN.txt |
| `results/scored_v2/judged_jobagno_constraints.csv` | `206604a62f86b26062a27d04b6bcaa7d44beffcff1dcb6678b99ba99d96e23da` | matches FROZEN.txt |
| `results/scored_v2/judged_bagnodistile_constraints.csv` | `025db8d29e463985e3e19b2214bc3d2c2c84632a2245cbf89b276884990091b7` | matches FROZEN.txt |
| `intents_scored_v2/intents.jsonl` | `6957d334626f7839d9f0d54dab070a64c838a46a96b7bdeb641db4a974e0613a` | matches FROZEN.txt |
| `intents_scored_v2/decline_filters.json` | `dce7410fd98cfdcc471494a5e6d252ad4f886d56c4a78c6f8077c755034f7eea` | matches FROZEN.txt |
| `results/scored_v2/qwen_ikea.csv` | `66fc19f91b6163a9c2f2f773c58a2674a71bb5a91f35e8e454c0124b583d6222` | matches FROZEN.txt |
| `results/scored_v2/qwen_deghi.csv` | `cdb1674c4e33fab01c7f833b0f4f2c0678e8be14916ae6db328dffb418cafdd4` | matches FROZEN.txt |
| `results/scored_v2/qwen_inbagno.csv` | `568600f550e24a1a0c33b5f65c931ec9c8c02da96cdfd3c832251f0b441490ed` | matches FROZEN.txt |
| `results/scored_v2/qwen_obi.csv` | `72468482b9d1b68c0cd96bcabd2ae0be385ba4a54cd2d930b19f8b70514f8fb7` | matches FROZEN.txt |
| `results/scored_v2/qwen_iperceramica.csv` | `52b6590218af38ed69b2c249d819de6ae64c1fe2d7ec75db9c8de45e8cbe19f3` | matches FROZEN.txt |
| `results/scored_v2/qwen_dwelli.csv` | `3c513e38af95aa55759473c1627d3db3df2297ff6b9e11f4160f87e080a049c8` | matches FROZEN.txt |
| `results/scored_v2/qwen_jobagno.csv` | `44431e941d59fa950747e9e567f74711479063e581a3d4df5b7e780eb4de683e` | matches FROZEN.txt |
| `results/scored_v2/qwen_bagnodistile.csv` | `882f4974bbe5aa4aac31feb884377a708f9e395c3bdc916c0f1d497977e5c827` | matches FROZEN.txt |
| `results/scored_v2/gpt_d0_ikea.csv` | `44e3f59b7decc5dd9e888cd7bf9635d43490303406d4e33a45f28ee3952ad1f0` | matches FROZEN.txt |
| `results/scored_v2/gpt_d0_deghi.csv` | `956f9748c728e8493a224e651e6ee6d8a8d19dfbc3cbf8f1ccbf16810b528c2c` | matches FROZEN.txt |
| `results/scored_v2/gpt_d0_inbagno.csv` | `6377acad85375bfa41d98ed6ddee0ca4ced83dbfbe1a69f752c76c2a4a073387` | matches FROZEN.txt |
| `results/scored_v2/gpt_d0_obi.csv` | `02f83330b2e628d6d0518d46996a6f01fdc0e0317381cce7f96a98fb8c292fab` | matches FROZEN.txt |
| `results/scored_v2/gpt_d0_iperceramica.csv` | `52ca69b2e9c54ef869c2a16b1d8a41cdeef146471849a8270473fb32887414d2` | matches FROZEN.txt |
| `results/scored_v2/gpt_d0_dwelli.csv` | `f7d149cb5e44486d1636c1c24d63ef201022b087b37c2008a876cc21e1214d1b` | matches FROZEN.txt |
| `results/scored_v2/gpt_d0_jobagno.csv` | `3c45859268ca660034530cefbb161d2af028231378cacdbf06ecfe784064de07` | matches FROZEN.txt |
| `results/scored_v2/gpt_d0_bagnodistile.csv` | `b5d91891830ff0a05b267ff218b0ccf83017c8ea38885f47b59bbbcf66d6bed5` | matches FROZEN.txt |
| `answer_keys_v2/fv1_00ddbcc1d4e4.json` | `93a20ccae4d3d5aa11d98aeb077f3d0a21f9b74835392763130682ac2d12fee1` | matches FROZEN.txt |
| `answer_keys_v2/fv1_0ff4490a2ed6.json` | `7e8276863c11465f5b196d0ffc05b5459df19bdfa2779ec6daba45de94a9c3a7` | matches FROZEN.txt |
| `answer_keys_v2/fv1_10c07aa71dca.json` | `2f6f1a5f509d8825e6b35e062969bf06f2836eb1936862e6a3f117dfebe3a666` | matches FROZEN.txt |
| `answer_keys_v2/fv1_13e35632ea58.json` | `a59f1e713393f221a4f95fbf8a00c411d86bc99bf2db39fe9dd49ff2ff4c9cbe` | matches FROZEN.txt |
| `answer_keys_v2/fv1_150d5f97cb99.json` | `86d2da0a6e719251ad9ae0fbab341d2b7a865f13a302c6445bccae63a790b5d6` | matches FROZEN.txt |
| `answer_keys_v2/fv1_16e95b8d3da2.json` | `e48ff5506042e7ceb987f1c5d74b2e66683c53a099f28579e8d80ba9ce10854f` | matches FROZEN.txt |
| `answer_keys_v2/fv1_1821a1bb1c77.json` | `72db8b723bb74a54a142a120f178a7213a5abee2eebdf34b510cb033f5b44f76` | matches FROZEN.txt |
| `answer_keys_v2/fv1_1d5e879bf54a.json` | `e79bd4b3e8cd7e54d68b064721bfd310fc1aff5874a6484c2fd221665b40a21a` | matches FROZEN.txt |
| `answer_keys_v2/fv1_1dadc41b5d68.json` | `78359471fad00942370ece0d02918b8aad4852f3503935842162111a0c119b8b` | matches FROZEN.txt |
| `answer_keys_v2/fv1_303e444ae08e.json` | `aaf5d97831e6b0d9a9aa28dbb892fdcc04d87377012daf27f3a1b6dbfa77feef` | matches FROZEN.txt |
| `answer_keys_v2/fv1_33d6b2f14298.json` | `e0f2cce1f170c97544ba3abdc2099cb81dac99e2ba32e2871f48f4b559ec1827` | matches FROZEN.txt |
| `answer_keys_v2/fv1_3a5c7f35db59.json` | `bdabcee9222b6720ea2ca9732bb6e625a589ad81ac86c4ce64e6f2cc129c6dc4` | matches FROZEN.txt |
| `answer_keys_v2/fv1_41fd5a45f923.json` | `604a20d345c69d5614a4b0fa2206a3d0675cd1f2c42cd6088b74ee5b0b6d39c1` | matches FROZEN.txt |
| `answer_keys_v2/fv1_421d32210b27.json` | `65239f3e762d17eb09e7792b5d9f08a441d3eeed4298fc506f4f918d742d3224` | matches FROZEN.txt |
| `answer_keys_v2/fv1_42984decf3fc.json` | `4a9f746f4236722ab4d18508957b6517a8b096c0c6e43ac9730571047978a749` | matches FROZEN.txt |
| `answer_keys_v2/fv1_44cbef97fc3a.json` | `b652353d95d8fddb4d45c8b6d971d856fc5cc23b59f6f88ca6e80643561d4078` | matches FROZEN.txt |
| `answer_keys_v2/fv1_46a398166dd4.json` | `1e942370b8685b9f0abf343b4d8fcb96d4fd2a49f79b5adf9876043e0c01a0e7` | matches FROZEN.txt |
| `answer_keys_v2/fv1_46adf6c1a23b.json` | `fc34c03521a77dc3b77dd16909d2017000bd54f5a3aa4d521476aee7fda48d4d` | matches FROZEN.txt |
| `answer_keys_v2/fv1_569cbb29c79a.json` | `349cda7f529144634e82c6e6f25783230fda649107c86d1d8291bc6aa66c8222` | matches FROZEN.txt |
| `answer_keys_v2/fv1_583f02025113.json` | `0c00ffd1175cf88eb99d858f9c8d1174fb48109aef2920f47a0daac91c947b2c` | matches FROZEN.txt |
| `answer_keys_v2/fv1_61a7c5f9fa43.json` | `5a3b143a603eb2d8cf4790f1879a2cb9c7ff9ada64006b1c5731a2efce8eeb19` | matches FROZEN.txt |
| `answer_keys_v2/fv1_621b498e6e30.json` | `247ee5ac56b5b1c8697371b3687228236be0938b41dbc45d390560b8cccf2bc2` | matches FROZEN.txt |
| `answer_keys_v2/fv1_645e9eea1363.json` | `d2c0fbc0dd41fbf1995087e921f6e068eca04517476e53e20a2041d52af546e1` | matches FROZEN.txt |
| `answer_keys_v2/fv1_67a51c4c8e1f.json` | `e744735e894a64daea6672eaeac89f49b52f14fad292f827ae80f0c38a2102df` | matches FROZEN.txt |
| `answer_keys_v2/fv1_690b28ff011c.json` | `4af5a262c5d38d3ed1b924206b85524a943f5b9248f6438f9957a6ce7bccab6e` | matches FROZEN.txt |
| `answer_keys_v2/fv1_6eb17dab8134.json` | `af90889612eb8d68e61e86ec08131f766af417d3898a4574f3d2a14a82bf1a5f` | matches FROZEN.txt |
| `answer_keys_v2/fv1_7116cc082bf6.json` | `3a283c8623cd33b56cbe639d45b7ed2f5085aa5100cc2a7615643e3896854daa` | matches FROZEN.txt |
| `answer_keys_v2/fv1_81485122c470.json` | `f230dcbbeee8983ff5ebce8bfe1487caa1352984e2807da0ead8f62ebe1cf327` | matches FROZEN.txt |
| `answer_keys_v2/fv1_89947c3b6002.json` | `035a4ccc4a66015961695d22526e5bb4939588bd6036d635dd0aac5d3b48bfe6` | matches FROZEN.txt |
| `answer_keys_v2/fv1_8fe806494d1c.json` | `c83a06e725d842b4ed8a909ddf0530dac7790805cb46081725478100c1474e5b` | matches FROZEN.txt |
| `answer_keys_v2/fv1_945c612588cd.json` | `916569c904af05c73dd74333c44dae30ee6c42e143f6dc67f7d4dfbcc0d5365e` | matches FROZEN.txt |
| `answer_keys_v2/fv1_971aa92bdd09.json` | `02140585b8b520e75429260a02dad411293234463945e4d80eafdfbc3c80746b` | matches FROZEN.txt |
| `answer_keys_v2/fv1_9a6c4ab1eb08.json` | `14d818a12c76067b2cb0d983b596706a0b24c1a5d60fa41271d9696c4bcfdfad` | matches FROZEN.txt |
| `answer_keys_v2/fv1_9bf45787c63b.json` | `9e6e34acc960528d8f6b153d6c58e11a38c550e22028d942174c608c654d2331` | matches FROZEN.txt |
| `answer_keys_v2/fv1_9c0244723427.json` | `c58704af01ead42ef00c2cf39ea3532797e18f1d3d8169b142a2a054c9c0a16a` | matches FROZEN.txt |
| `answer_keys_v2/fv1_aa6d53265c13.json` | `482912922158d8d7326e150e69a87d59d90631e0674c56e914f3848ee4778eac` | matches FROZEN.txt |
| `answer_keys_v2/fv1_ad1cd1974500.json` | `08b84fcc6700dd7e8e176282d3d0ebb0fcd10714008ae75081f5e32fa9046126` | matches FROZEN.txt |
| `answer_keys_v2/fv1_ae103e6f5d15.json` | `88d72c38c831fb5299ab276dd55e2ffbecd28fedb36958dc9df55a565e77cd24` | matches FROZEN.txt |
| `answer_keys_v2/fv1_b5e0890ccb76.json` | `fec9fe248f7ad919a6916f6b07a66a4f087717091a638b097613d3fb67104018` | matches FROZEN.txt |
| `answer_keys_v2/fv1_b6fde1ff9f82.json` | `1f48b2f0214d1ddb8c1774fa73d8f9d17e89bbcba1cdc228e6f37e30daa6bc60` | matches FROZEN.txt |
| `answer_keys_v2/fv1_b9f7be165316.json` | `ab94f1b526ff8eed4b1445da5630a63ea39f54c2175cc8079981d093134a931d` | matches FROZEN.txt |
| `answer_keys_v2/fv1_bee2e01d94a5.json` | `d6153aad90f03db012b9ebd66daa49ce85400486fd5e6aa1a0ecbb1a474b0254` | matches FROZEN.txt |
| `answer_keys_v2/fv1_bfb7f433a612.json` | `16836211456e947c2ad4c349ca268b0fec661309e0dda164c1d62bb4ebcd9121` | matches FROZEN.txt |
| `answer_keys_v2/fv1_c1b6cfd03c88.json` | `844eb95112d99ad738882a5022cdd511e0ab920684f823a96ace4066d5d90aaf` | matches FROZEN.txt |
| `answer_keys_v2/fv1_c201647efe26.json` | `3e0c6b7208dca0b1b26a0360c3c0076e05fdf25b54788cd3540d4cd0646a0825` | matches FROZEN.txt |
| `answer_keys_v2/fv1_c9e79eea0f38.json` | `e0418e1b2bb0758f2c1bc448a32f8242bd7d5fa953ac04f7ced8f976915999ab` | matches FROZEN.txt |
| `answer_keys_v2/fv1_ca21cbca9900.json` | `e3adea4a3a806a2494bc3375cf6e6f023a6a0416a938d6779b72f4fb1aa70899` | matches FROZEN.txt |
| `answer_keys_v2/fv1_cef40f2e2500.json` | `9dd62f6d513b53bd08b15c820309a8f096d1b8c0678d8c1c24d1f03e4c1cb94a` | matches FROZEN.txt |
| `answer_keys_v2/fv1_d0b2a35bc5ad.json` | `c3900a88c77ef5e514a0f9f03b55b3d953319f0880626408c51fde3cb47cac51` | matches FROZEN.txt |
| `answer_keys_v2/fv1_d3a7d5c87338.json` | `f2f973eaa64632f84b32bb691bc0620226a3b113998e0c7fc38694d7fd33eb3e` | matches FROZEN.txt |
| `answer_keys_v2/fv1_da7bc9a1cce4.json` | `bf166d94fa7839def6d46f278c0741739099bfdecd762406822bc06e9da70692` | matches FROZEN.txt |
| `answer_keys_v2/fv1_daf455077a99.json` | `796ca4c72df8de5efd32b3f0a07a915a3381cdbd77117dc69afaf59a011b7511` | matches FROZEN.txt |
| `answer_keys_v2/fv1_dd4c2ef2b900.json` | `8184b477b96db61138d41e8785375b4e6913bbee390c059103e4a4be4e77982d` | matches FROZEN.txt |
| `answer_keys_v2/fv1_dd9861086ec3.json` | `555af6c5200891b25b9e674f139faceebed612890e16ac776fbdbb8ae6790099` | matches FROZEN.txt |
| `answer_keys_v2/fv1_e061bb1c72c6.json` | `1b4c6900077583f8bb0743d08b649c4216092de0d2899b8301f388ea313710ea` | matches FROZEN.txt |
| `answer_keys_v2/fv1_e0831ca6fed5.json` | `fb2ac2a23039727b12683d5ea225dbe80eadb20daa916876fe01bb1c260375ca` | matches FROZEN.txt |
| `answer_keys_v2/fv1_e1f3fc05c87c.json` | `e2effaff938c74a620dbf67819cc098d588f527974ea35c44d73ce7a5492a79f` | matches FROZEN.txt |
| `answer_keys_v2/fv1_ee0f2291de19.json` | `48072d3e28948bc8453a23a66368458b18dfab9007d1bae8d3b66e0a443696cb` | matches FROZEN.txt |
| `answer_keys_v2/fv1_ef3a707e6822.json` | `90c6e4023ec281794371199ad76c093f69288df64d45d986d4a040ba0c4347e7` | matches FROZEN.txt |
| `answer_keys_v2/fv1_f0bbb7c42089.json` | `c944d6fa95e09298f69f7e897f251393e49bb6712ce947101fb4dbaa35e4b281` | matches FROZEN.txt |
| `harness/records/ikea_s2/ (aggregate of 898 record files)` | `c4d235b913bbf326ff2f63939219740dd988be05810dfe7b08a9f736b0c414fb` | matches FROZEN.txt |
| `harness/records/deghi_s2/ (aggregate of 21684 record files)` | `5328a8622d69cbf55199f420a14242fd3991b225cc7164f63058f80d7bf161fb` | matches FROZEN.txt |
| `harness/records/inbagno_s2/ (aggregate of 7296 record files)` | `a6b9b1a18cca028e5338fdd48918c51d63a56d55659e1452a93a216eab7af722` | matches FROZEN.txt |
| `harness/records/obi_s2/ (aggregate of 10397 record files)` | `50a5c3c24bc0541a4b7ab44cf8afae3b05c907dd390eaeba734afaa944137484` | matches FROZEN.txt |
| `harness/records/iperceramica_s2/ (aggregate of 7620 record files)` | `f1ea8f2c3ec489be8a8d2a0346da033a493cd0070d03a62bd76e61898054e6ef` | matches FROZEN.txt |
| `harness/records/dwelli_s2/ (aggregate of 6596 record files)` | `3270ce0fc11ebb34a5d32c1f8fb7f04e43f25f3201f2c2ad578d6afee44391b9` | matches FROZEN.txt |
| `harness/records/jobagno_s2/ (aggregate of 2408 record files)` | `5c7b6ecaddd840d99cacc2f7fdc8f08c2fbcbeed284302602bc91f744cc1262b` | matches FROZEN.txt |
| `harness/records/bagnodistile_s2/ (aggregate of 643 record files)` | `1eea418f332755d99ec284eb3dc69e26d47789bd3a776c80efe22d200c0565f9` | matches FROZEN.txt |
| `harness/traces/ (aggregate of the 960 traces of these runs; in FROZEN_ADDENDUM.txt, not in FROZEN.txt)` | `bc97c8eb64327b56158c438647393056780066dec764e525452c9a1a0e848c59` | matches FROZEN_ADDENDUM.txt; identical to the git tag scored_v2_final |
