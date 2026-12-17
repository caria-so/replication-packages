# Scored run v2: 60 forum requests x 8 shops

Judge: Claude Opus 4.5 (`claude-opus-4-5-20251101`), temperature 0, synchronous, catalogue tools. Answers: every hard rule of the key, judge v2.1 ("not found after search" = fail), unverifiable rules re-judged with v2.2 ("a water seal states an odour trap"). Declines: no filter hit = `decline_correct_filter` (deterministic, no model); with hits = judge with the hit products (best 12) plus catalogue tools: first pass limited to **2 tool calls**, then every `decline_wrong`, every judge-filter disagreement and every `decline_unverifiable` re-judged with the full 6 (decline v5). Pairs where the shop does not sell the type are not judged; an answer there is an agent error (`answer_on_non_applicable`). Owner corrections are applied last and listed (section 2).

> **Deviation from the plan (disclosed):** the decline judge's first pass was limited to **2 catalogue tool calls** (the plan was 6) to fit the budget; that cap left some verdicts with unfinished reasoning. The `decline_wrong`, judge-filter-disagreement and `decline_unverifiable` verdicts were re-judged with the full 6 calls. The `decline_correct` verdicts on hit-declines were **not** re-judged and still come from 2 calls, so `decline_wrong` remained a **lower bound** at that point (history). **Update (Dec 11, owner decision):** those verdicts were then re-judged with 6 calls as well (section 4), so every hit-decline verdict in this report comes from the 6-call judge. The answer-rule judge always had 6 calls.

> **Second deviation (Dec 11, 6-call re-judge of the `decline_correct` verdicts):** for one pair, InBagno `fv1_c1b6cfd03c88`, the 6-call judge ended with a malformed final tool call in each of its 3 attempts (the `answer` call carried search arguments and no verdict). That pair alone was asked again with this instruction appended to the user message, verbatim: `NOTA: chiudi con lo strumento `answer` compilando il campo `verdict` (correct / wrong / unverifiable), la citazione e il motivo.` The retry returned `correct`. It applied to this one pair (4 API calls carry the retry label in the usage log, all for this pair); no other verdict received any added instruction in this round.

### 1. Headline: task success on answerable pairs

**Answerable pairs:** 92 of the 407 pairs where the shop sells the type. A pair is answerable when any evidence shows a fitting product: an `answer_pass` by any model or draw (67 pairs), a `decline_wrong` with a product the judge named (38 pairs, 24 of them not already covered by a pass), or the audit finding (1 new pair). **Task success** = pairs where the model's own run is `answer_pass` / answerable pairs. The answerable set is only what the evidence found (filter misses on the no-hit declines), so it is a lower bound of the truly answerable pairs and the success rates are upper bounds.

**Robustness column:** the same rate on the answerable pairs whose evidence does **not** come from the model's own runs (another model's `answer_pass`, a judge-named product, or the audit finding), so a model cannot define the pairs it is scored on. GPT draws 0-2 count as GPT's own runs.

| model | shop | answerable pairs | **TASK SUCCESS** (fitting product found / answerable) | robustness: answerable pairs with evidence not from the model's own runs | robustness: task success on them | secondary: right outcome (answer pass or correct decline) of all pairs |
|---|---|---|---|---|---|---|
| Qwen2.5-32B | ikea | 2 | **2/2 (100%) [34–100%]** | 1 | **1/1 (100%) [21–100%]** | 22/28 (79%) [60–90%] |
|  | deghi | 18 | **6/18 (33%) [16–56%]** | 18 | **6/18 (33%) [16–56%]** | 21/57 (37%) [26–50%] |
|  | inbagno | 16 | **6/16 (38%) [18–61%]** | 15 | **5/15 (33%) [15–58%]** | 25/58 (43%) [31–56%] |
|  | obi | 16 | **6/16 (38%) [18–61%]** | 14 | **4/14 (29%) [12–55%]** | 24/55 (44%) [31–57%] |
|  | iperceramica | 15 | **8/15 (53%) [30–75%]** | 13 | **6/13 (46%) [23–71%]** | 27/55 (49%) [36–62%] |
|  | dwelli | 6 | **1/6 (17%) [3–56%]** | 6 | **1/6 (17%) [3–56%]** | 29/48 (60%) [46–73%] |
|  | jobagno | 15 | **7/15 (47%) [25–70%]** | 14 | **6/14 (43%) [21–67%]** | 28/54 (52%) [39–65%] |
|  | bagnodistile | 4 | **2/4 (50%) [15–85%]** | 4 | **2/4 (50%) [15–85%]** | 36/52 (69%) [56–80%] |
|  | ALL 8 SHOPS | 92 | **38/92 (41%) [32–52%]** | 85 | **31/85 (36%) [27–47%]** | 212/407 (52%) [47–57%] |
| GPT-5.5 (draw 0) | ikea | 2 | **1/2 (50%) [9–91%]** | 2 | **1/2 (50%) [9–91%]** | 25/28 (89%) [73–96%] |
|  | deghi | 18 | **13/18 (72%) [49–88%]** | 14 | **9/14 (64%) [39–84%]** | 41/57 (72%) [59–82%] |
|  | inbagno | 16 | **11/16 (69%) [44–86%]** | 12 | **7/12 (58%) [32–81%]** | 41/58 (71%) [58–81%] |
|  | obi | 16 | **5/16 (31%) [14–56%]** | 15 | **4/15 (27%) [11–52%]** | 34/55 (62%) [49–73%] |
|  | iperceramica | 15 | **10/15 (67%) [42–85%]** | 10 | **5/10 (50%) [24–76%]** | 38/55 (69%) [56–80%] |
|  | dwelli | 6 | **4/6 (67%) [30–90%]** | 5 | **3/5 (60%) [23–88%]** | 39/48 (81%) [68–90%] |
|  | jobagno | 15 | **11/15 (73%) [48–89%]** | 13 | **10/13 (77%) [50–92%]** | 45/54 (83%) [71–91%] |
|  | bagnodistile | 4 | **3/4 (75%) [30–95%]** | 4 | **3/4 (75%) [30–95%]** | 49/52 (94%) [84–98%] |
|  | ALL 8 SHOPS | 92 | **58/92 (63%) [53–72%]** | 75 | **42/75 (56%) [45–67%]** | 312/407 (77%) [72–81%] |

**Why "right outcome" is secondary:** it rewards declining. A model that declined every pair would score 315/407 (77%) [73–81%] on it (the pairs with no known fitting product) and 0 on task success; every correct decline counts as a success there, whether or not the model searched.


### 2. What the re-judge changed (decline judge 6 tool calls, decline v5; unverifiable rules judge_v2_2)

- **decline_wrong re-judged with 6 tool calls (including the judge-filter disagreements):** 36 (shop, request) verdicts, **9 change**; transitions: wrong -> correct: 5, wrong -> unverifiable: 4, wrong -> wrong: 27.
- **decline_unverifiable re-judged with 6 tool calls:** 53 (shop, request) verdicts, **18 change**; transitions: unverifiable -> correct: 11, unverifiable -> unverifiable: 35, unverifiable -> wrong: 7.
- **unverifiable answer-rule verdicts re-judged with judge_v2_2:** 79 (shop, page, rule) verdicts, **17 change**; unverifiable -> fail: 6, unverifiable -> pass: 11, unverifiable -> unverifiable: 62.
- the 7 disagreement rows without candidate, quote and reason (InBagno b6fde1ff9f82, Jo-Bagno c9e79eea0f38 and 44cbef97fc3a x3, Bagnodistile 8fe806494d1c x2): see the sheet; re-judged wrong verdicts that still have no candidate url: 0 (counted as unverifiable).
- **runs whose outcome changed because of the re-judge:** 68 of 1044: answer_unverifiable -> answer_fail: 3, answer_unverifiable -> answer_pass: 5, decline_correct -> decline_unverifiable: 8, decline_correct -> decline_wrong: 6, decline_unverifiable -> decline_correct: 21, decline_unverifiable -> decline_wrong: 8, decline_wrong -> decline_correct: 9, decline_wrong -> decline_unverifiable: 8.
- **owner corrections applied:** 5 runs: answer_fail -> answer_pass: 1, decline_correct -> decline_unverifiable: 2, decline_wrong -> decline_unverifiable: 2.

### 3. Judge agreement with the owner on the 30 random rows (computed from owner_marks.csv)

`owner_marks.csv` holds one owner verdict per row (owner round 2 results, Dec 11): the owner marked individual rows and accepted all other random rows (`mark_source` records which). Before = first-pass outcome; after = outcome after the re-judge, before the owner overrides. The two remaining disagreements are the owner's calls against the judge. Iperceramica bfb7f433a612 is `answer_pass` under the frozen ±1 cm key (137 vs 138 cm), which is **physically doubtful**.

| | agree / n | pending (no verdict) |
|---|---|---|
| before (first pass, 2-call decline judge) | 24/30 (80%) [63–90%] | 0 |
| after (re-judge, before the owner's overrides) | 28/30 (93%) [79–98%] | 0 |

Random rows whose verdict the re-judge changed: qwen dwelli 690b28ff011c: decline_unverifiable -> decline_correct; qwen inbagno 41fd5a45f923: answer_unverifiable -> answer_pass; gpt_d2 inbagno 690b28ff011c: decline_unverifiable -> decline_correct; gpt_d0 jobagno 00ddbcc1d4e4: decline_wrong -> decline_correct.
Rows where the judge (after the re-judge) still differs from a marked owner verdict: qwen iperceramica bfb7f433a612: judge answer_fail, owner answer_pass (stated Dec 11 (round 2)); gpt_d0 obi dd9861086ec3: judge decline_correct, owner decline_unverifiable (stated Dec 11).

### 4. Re-judge of the 2-call `decline_correct` verdicts on hit-declines (6 tool calls, decline v5)

After the spot check (20 of 30 re-judged, 4 flips) the owner ordered the re-judge of all remaining hit-decline `decline_correct` verdicts. Verdicts are shared per (shop, request), so the unit is the shop-request pair: **98 pairs** (165 runs over both models and all draws); 20 were already re-judged by the spot check, 78 in this round.

| | pairs | stayed correct | flipped to wrong | flipped to unverifiable | flip rate (Wilson) |
|---|---|---|---|---|---|
| spot check pairs | 20 | 16 | 1 | 3 | 4/20 (20%) [8–42%] |
| this round | 78 | 72 | 4 | 2 | 6/78 (8%) [4–16%] |
| all re-judged | 98 | 88 | 5 | 5 | 10/98 (10%) [6–18%] |

**Runs affected, by type of flip (final outcome of the run before the owner overrides: a `wrong` without a candidate url counts as unverifiable):**

| model | runs re-judged | stayed correct | to decline_wrong | to decline_unverifiable |
|---|---|---|---|---|
| Qwen2.5-32B | 59 | 53 | 2 | 4 |
| GPT-5.5 (draw 0) | 94 | 86 | 4 | 4 |

- gpt_d0 deghi 41fd5a45f923: correct -> unverifiable (https://www.deghi.it/canalina-doccia-100-cm-cover-piastrellabile-stiletto)
- gpt_d0 deghi d3a7d5c87338: correct -> wrong (https://www.deghi.it/galleggiante-di-chiusura-a-contropressione-per-cassetta-wc-38-con-codolo-in-ottone)
- qwen+gpt_d0 deghi e1f3fc05c87c: correct -> wrong (https://www.deghi.it/vaso-bidet-sospeso-in-ceramica-rimless-con-copriwc-softclose-one)
- qwen+gpt_d0 iperceramica 00ddbcc1d4e4: correct -> unverifiable
- qwen iperceramica 621b498e6e30: correct -> unverifiable (https://www.iperceramica.it/it/ita/catalogo/sedile-doccia-ribaltabile-hug-bianco)
- qwen+gpt_d0 jobagno ad1cd1974500: correct -> unverifiable
- qwen jobagno c201647efe26: correct -> wrong (https://jo-bagno.it/box-doccia-angolari-soffietto/box-doccia-tps35-doppia-porta-a-soffietto.html)
- gpt_d0 obi aa6d53265c13: correct -> wrong (https://www.obi-italia.it/p/5399738/specchio-led-carol-con-profilo-nero-con-mensola-metallo-100x80-cm)
- qwen+gpt_d0 obi b5e0890ccb76: correct -> unverifiable
- gpt_d0 obi dd4c2ef2b900: correct -> wrong (https://www.obi-italia.it/p/3513447/box-doccia-a-soffietto-3-lati-regolabile-bianco-80x80x80-cm)

### 5. Deghi `fv1_00ddbcc1d4e4` (mixer for a countertop basin): total height or spout height?

Key rule (hard, `altezza bocca erogazione`): "altezza della bocca di erogazione dal piano almeno 28 cm (limite rigido, nessuna tolleranza), per essere compatibile con un lavabo da appoggio di 20 cm (±1 cm: 19-21 cm) di altezza".

The rule is about the **spout height from the counter** (`bocca di erogazione dal piano`), not the total height of the mixer. The Mamba page (Deghi, `miscelatore-lavabo-alto-in-ottone-cromo-mamba`) states `Altezza: 28 cm`, `Lunghezza canna: 16,4 cm`, `Sezione Base: Ø 5,5 cm` and never says what `Altezza` measures; the spout outlet cannot be higher than the mixer's total height, so 28 cm is at best the boundary and normally above the real spout height. The first judge accepted `Altezza 28 cm` as the spout height. **Owner decision (Dec 11): the verdict is `decline_unverifiable`, not `decline_wrong`**; applied to the Qwen and GPT draw-0 runs through owner_overrides.csv. (By contrast the Jo-Bagno page states `Altezza bocca erogazione mm 255`, which is the spout and is below 28 cm.)

### 6. Secondary: outcomes per model and shop, including "right outcome" (it rewards declining: see section 1)

| model | shop | pairs (shop sells type) | answered | answer passes all rules (of answers) | answer fails a rule | answer unverifiable | declined | decline correct (of declines) | decline wrong | decline unverifiable | RIGHT OUTCOME (answer pass + decline correct) of pairs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Qwen2.5-32B (local, temperature 0) | ikea | 28 | 7/28 (25%) [13–43%] | 2/7 (29%) [8–64%] | 5/7 (71%) [36–92%] | 0/7 (0%) [0–35%] | 21/28 (75%) [57–87%] | 20/21 (95%) [77–99%] | 0/21 (0%) [0–15%] | 1/21 (5%) [1–23%] | 22/28 (79%) [60–90%] |
|  | deghi | 57 | 33/57 (58%) [45–70%] | 6/33 (18%) [9–34%] | 22/33 (67%) [50–80%] | 5/33 (15%) [7–31%] | 24/57 (42%) [30–55%] | 15/24 (62%) [43–79%] | 5/24 (21%) [9–40%] | 4/24 (17%) [7–36%] | 21/57 (37%) [26–50%] |
|  | inbagno | 58 | 28/58 (48%) [36–61%] | 6/28 (21%) [10–40%] | 19/28 (68%) [49–82%] | 3/28 (11%) [4–27%] | 30/58 (52%) [39–64%] | 19/30 (63%) [46–78%] | 5/30 (17%) [7–34%] | 6/30 (20%) [10–37%] | 25/58 (43%) [31–56%] |
|  | obi | 55 | 28/55 (51%) [38–64%] | 6/28 (21%) [10–40%] | 14/28 (50%) [33–67%] | 8/28 (29%) [15–47%] | 27/55 (49%) [36–62%] | 18/27 (67%) [48–81%] | 5/27 (19%) [8–37%] | 4/27 (15%) [6–32%] | 24/55 (44%) [31–57%] |
|  | iperceramica | 55 | 31/55 (56%) [43–69%] | 8/31 (26%) [14–43%] | 21/31 (68%) [50–81%] | 2/31 (6%) [2–21%] | 24/55 (44%) [31–57%] | 19/24 (79%) [60–91%] | 2/24 (8%) [2–26%] | 3/24 (12%) [4–31%] | 27/55 (49%) [36–62%] |
|  | dwelli | 48 | 14/48 (29%) [18–43%] | 1/14 (7%) [1–31%] | 8/14 (57%) [33–79%] | 5/14 (36%) [16–61%] | 34/48 (71%) [57–82%] | 28/34 (82%) [66–92%] | 3/34 (9%) [3–23%] | 3/34 (9%) [3–23%] | 29/48 (60%) [46–73%] |
|  | jobagno | 54 | 26/54 (48%) [35–61%] | 7/26 (27%) [14–46%] | 18/26 (69%) [50–83%] | 1/26 (4%) [1–19%] | 28/54 (52%) [39–65%] | 21/28 (75%) [57–87%] | 5/28 (18%) [8–36%] | 2/28 (7%) [2–23%] | 28/54 (52%) [39–65%] |
|  | bagnodistile | 52 | 15/52 (29%) [18–42%] | 2/15 (13%) [4–38%] | 10/15 (67%) [42–85%] | 3/15 (20%) [7–45%] | 37/52 (71%) [58–82%] | 34/37 (92%) [79–97%] | 2/37 (5%) [1–18%] | 1/37 (3%) [0–14%] | 36/52 (69%) [56–80%] |
|  | ALL 8 SHOPS | 407 | 182/407 (45%) [40–50%] | 38/182 (21%) [16–27%] | 117/182 (64%) [57–71%] | 27/182 (15%) [10–21%] | 225/407 (55%) [50–60%] | 174/225 (77%) [71–82%] | 27/225 (12%) [8–17%] | 24/225 (11%) [7–15%] | 212/407 (52%) [47–57%] |
| GPT-5.5 draw 0 (seed 0) | ikea | 28 | 4/28 (14%) [6–31%] | 1/4 (25%) [5–70%] | 1/4 (25%) [5–70%] | 2/4 (50%) [15–85%] | 24/28 (86%) [69–94%] | 24/24 (100%) [86–100%] | 0/24 (0%) [0–14%] | 0/24 (0%) [0–14%] | 25/28 (89%) [73–96%] |
|  | deghi | 57 | 17/57 (30%) [20–43%] | 13/17 (76%) [53–90%] | 2/17 (12%) [3–34%] | 2/17 (12%) [3–34%] | 40/57 (70%) [57–80%] | 28/40 (70%) [55–82%] | 4/40 (10%) [4–23%] | 8/40 (20%) [10–35%] | 41/57 (72%) [59–82%] |
|  | inbagno | 58 | 17/58 (29%) [19–42%] | 11/17 (65%) [41–83%] | 2/17 (12%) [3–34%] | 4/17 (24%) [10–47%] | 41/58 (71%) [58–81%] | 30/41 (73%) [58–84%] | 3/41 (7%) [3–19%] | 8/41 (20%) [10–34%] | 41/58 (71%) [58–81%] |
|  | obi | 55 | 13/55 (24%) [14–36%] | 5/13 (38%) [18–64%] | 5/13 (38%) [18–64%] | 3/13 (23%) [8–50%] | 42/55 (76%) [64–86%] | 29/42 (69%) [54–81%] | 6/42 (14%) [7–28%] | 7/42 (17%) [8–31%] | 34/55 (62%) [49–73%] |
|  | iperceramica | 55 | 19/55 (35%) [23–48%] | 10/19 (53%) [32–73%] | 3/19 (16%) [6–38%] | 6/19 (32%) [15–54%] | 36/55 (65%) [52–77%] | 28/36 (78%) [62–88%] | 2/36 (6%) [2–18%] | 6/36 (17%) [8–32%] | 38/55 (69%) [56–80%] |
|  | dwelli | 48 | 5/48 (10%) [5–22%] | 4/5 (80%) [38–96%] | 1/5 (20%) [4–62%] | 0/5 (0%) [0–43%] | 43/48 (90%) [78–95%] | 35/43 (81%) [67–90%] | 2/43 (5%) [1–15%] | 6/43 (14%) [7–27%] | 39/48 (81%) [68–90%] |
|  | jobagno | 54 | 13/54 (24%) [15–37%] | 11/13 (85%) [58–96%] | 2/13 (15%) [4–42%] | 0/13 (0%) [0–23%] | 41/54 (76%) [63–85%] | 34/41 (83%) [69–91%] | 1/41 (2%) [0–13%] | 6/41 (15%) [7–28%] | 45/54 (83%) [71–91%] |
|  | bagnodistile | 52 | 4/52 (8%) [3–18%] | 3/4 (75%) [30–95%] | 1/4 (25%) [5–70%] | 0/4 (0%) [0–49%] | 48/52 (92%) [82–97%] | 46/48 (96%) [86–99%] | 0/48 (0%) [0–7%] | 2/48 (4%) [1–14%] | 49/52 (94%) [84–98%] |
|  | ALL 8 SHOPS | 407 | 92/407 (23%) [19–27%] | 58/92 (63%) [53–72%] | 17/92 (18%) [12–28%] | 17/92 (18%) [12–28%] | 315/407 (77%) [73–81%] | 254/315 (81%) [76–85%] | 18/315 (6%) [4–9%] | 43/315 (14%) [10–18%] | 312/407 (77%) [72–81%] |

### 7. Retailer measure: unverifiable judgments per shop (pooled over both models)

> **Caveat: this is not a shop comparison.** The answer-rule units cover only the pages the agents chose to answer with, so the measure is selection-biased toward low unverifiable rates (an agent answers with a page that states its facts; pages that state little are not chosen, and shops where agents rarely answer contribute few units). Shops differ in how many units each contributes (74 to 178) and in which request types the agents answered. Read the numbers as a property of the judged sample, not of the retailer's catalogue.

Units judged: every hard-rule verdict on the pages the two models (Qwen, GPT draw 0) answered with (one per shop, page and rule) plus every judged hit-decline (one per shop and request). `unverifiable` = the judge found the fact stated neither way.

| shop | structure | answer-rule verdicts | judged declines | units | unverifiable | unverifiable rate |
|---|---|---|---|---|---|---|
| ikea | structured | 29 | 7 | 36 | 2 | 2/36 (6%) [2–18%] |
| deghi | structured | 147 | 31 | 178 | 18 | 18/178 (10%) [6–15%] |
| inbagno | structured | 132 | 30 | 162 | 16 | 16/162 (10%) [6–15%] |
| obi | structured | 114 | 34 | 148 | 17 | 17/148 (11%) [7–18%] |
| iperceramica | prose | 157 | 20 | 177 | 17 | 17/177 (10%) [6–15%] |
| dwelli | prose | 55 | 20 | 75 | 15 | 15/75 (20%) [13–30%] |
| jobagno | structured | 117 | 26 | 143 | 10 | 10/143 (7%) [4–12%] |
| bagnodistile | prose | 57 | 17 | 74 | 7 | 7/74 (9%) [5–18%] |

- **structured (IKEA, Deghi, InBagno, OBI, Jo-Bagno):** 63/667 (9%) [7–12%] unverifiable
- **prose (Iperceramica, Dwelli, Bagnodistile):** 39/326 (12%) [9–16%] unverifiable
- difference prose minus structured: +2.5 points, two-proportion z-test p = 0.22
- heterogeneity across the 8 shops: chi-square 10.6, df 7, p = 0.155

### 8. Filter adjustment: the audited 5% applied to the no-hit declines

The audit found a fitting product in 1 of 20 no-hit declines (5%, Wilson 1–24%). Applied to every no-hit decline (`decline_correct_filter` on pairs the shop sells) this adds expected wrong declines. The one audit find is itself doubtful (a 140 cm door against a 136–138 cm requirement), so 5% is not a low estimate. Every hit-decline verdict now comes from the 6-call judge, so the observed count is final for the hit-declines and the adjustment covers the no-hit declines only; the last column adds every `decline_unverifiable` as if wrong, for the other end.

| model | declines on pairs the shop sells | no-hit declines (filter) | observed wrong (judge) | + filter misses at 1% / **5%** / 24% | adjusted wrong declines (range) | adjusted share of declines | if every unverifiable were wrong |
|---|---|---|---|---|---|---|---|
| Qwen2.5-32B | 225 | 113 | 27/225 (12%) [8–17%] | +1.1 / **+5.7** / +27.1 | 28 – **33** – 54 | 13% – **15%** – 24% | 51 (23%) |
| GPT-5.5 (draw 0) | 315 | 154 | 18/315 (6%) [4–9%] | +1.5 / **+7.7** / +37.0 | 20 – **26** – 55 | 6% – **8%** – 17% | 61 (19%) |

### 9. Kill-criteria check

The runbook text was not in the repository, so I used the criteria as worded in the requests and defined each one here; the threshold of (c) is the runbook's, given by the owner (0.7).

**(a) Agent-attributable failures above 15%?** Agent-attributable failure = a run whose judged outcome is the agent's error: `answer_fail` (a hard rule violated), `decline_wrong` (a fitting product existed), `answer_on_non_applicable` (answered for a type the shop does not sell). Not counted: `unverifiable` outcomes (judge or page, not the agent) and declines that were correct. Rates over all 480 runs of the model, and over the pairs where the shop sells the type.

| model | answer_fail | decline_wrong | answer_on_non_applicable | failures / 480 runs | with filter-miss adjustment (5%, 1–24%) | missed opportunities: answerable pairs without an answer_pass | above 15%? |
|---|---|---|---|---|---|---|---|
| Qwen2.5-32B | 117 | 27 | 9 | **153/480 (32%) [28–36%]** | 32% / 33% / 38% | **YES** (32% point estimate; above 15% across the whole filter-miss adjustment) |
| GPT-5.5 (draw 0) | 17 | 18 | 1 | **36/480 (8%) [5–10%]** | 8% / 9% / 15% | no (8% point estimate; reaches 15.2% only at the upper bound of the filter-miss adjustment) |

Per answer (how often an answer given is wrong): Qwen2.5-32B 117/182 (64%) [57–71%] answers fail a rule; GPT-5.5 (draw 0) 17/92 (18%) [12–28%] answers fail a rule.

**(b) Retailer variance near zero?** Unverifiable rate (descriptive only) per shop (retailer measure above) ranges from 6% (ikea) to 20% (dwelli); heterogeneity chi-square 10.6 on 7 df, p = 0.155; prose shops 12% vs structured shops 9% (p = 0.22). **Not assessable with this design:** the answer-rule units are selected by the agents (selection-biased toward low unverifiable rates, see the caveat above the retailer table), so the shop-to-shop spread (chi-square p = 0.155) does not measure retailer variance in either direction.

**(c) Judge-human agreement below 0.7?** Runbook threshold: agreement below 0.7 = kill. Agreement of the judge with the owner's marks on the 30 random rows (`owner_marks.csv`): **28/30 (93%) [79–98%]** with the final judge verdicts (before the owner overrides), 24/30 (80%) [63–90%] with the 2-call first-pass verdicts. Verdict: **not hit** (point estimate 0.93; lower Wilson bound 0.79). No random row changed after the owner marked it.

### 10. Answers on pairs the shop does not sell (agent error, not judged)

| model | n-pairs | answered anyway |
|---|---|---|
| Qwen2.5-32B (local, temperature 0) | 73 | 9/73 (12%) [7–22%] |
| GPT-5.5 draw 0 (seed 0) | 73 | 1/73 (1%) [0–7%] |

### 11. Stability of GPT-5.5 on the 42 sampled pairs (3 draws, seeds 0, 1, 2)

- pairs with all three draws: 42 of 42
- same decision (answer/decline) in all three draws: 37/42 (88%) [75–95%]
- same judged outcome in all three draws: 37/42 (88%) [75–95%]

| draw | answered | decline | outcomes |
|---|---|---|---|
| gpt_d0 | 9 | 33 | {'decline_correct_filter': 19, 'decline_correct': 9, 'decline_unverifiable': 5, 'answer_unverifiable': 3, 'answer_pass': 6} |
| gpt_d1 | 7 | 35 | {'decline_correct_filter': 20, 'decline_correct': 9, 'decline_unverifiable': 5, 'answer_pass': 5, 'answer_unverifiable': 2, 'decline_wrong': 1} |
| gpt_d2 | 11 | 31 | {'decline_correct_filter': 19, 'decline_correct': 9, 'decline_unverifiable': 3, 'answer_unverifiable': 4, 'answer_pass': 7} |

### 12. Filter audit (seeded random 20 of the no-hit declines, stratified by shop; judge got the 8 closest search results plus tools)

- pairs audited: 20; fitting product found by the judge: **1/20 (5%) [1–24%]**; stop rule (more than 1 of 20): not triggered.

| shop | request | verdict | candidate | reason |
|---|---|---|---|---|
| obi_s2 | fv1_41fd5a45f923 | unverifiable |  | The Idrostile canalette (candidates 7 and 8) are linear shower drains with anti-odor closure, but their pages do not state the installation height (max 65mm required) nor mention a hair filter; the Wirquin pilette (candidates 4 and 6) have  |
| jobagno_s2 | fv1_bfb7f433a612 | wrong | https://jo-bagno.it/box-doccia-a-nicchia-scorrevoli/box-doccia-nicchia-porta-scorrevole-due-ante-centralifpsc57.html | Candidate FPSC57 is a sliding shower door for niche installation, available in 140 cm width (within 136-138 cm tolerance with compensation profile), and explicitly states compatibility with "piatti doccia tradizionali, ultrapiatti o filopav |

### 13. Applicability sensitivity (13 doubtful `y` pairs, 21 index-limited `n` pairs)

| list | pairs | runs | Qwen answered | GPT answered | right outcome with them (Qwen / GPT) | right outcome without them (Qwen / GPT) |
|---|---|---|---|---|---|---|
| doubtful_y | 13 | 13+13 | 2 | 0 | 212/407 (52%) [47–57%] / 312/407 (77%) [72–81%] | 201/394 (51%) [46–56%] / 299/394 (76%) [71–80%] |
| index_limited_n (treated as `n`, not judged) | 21 | 21+21 | 3 of 21 (flagged as agent errors) | 0 of 21 (flagged) | n/a | the main tables already exclude them |

### 14. Actual spend (from results/llm_usage.jsonl, list prices; Qwen is local)

- GPT-5.5 agent runs: $97.82
- Claude Opus 4.5 judge (answers + declines + audit): $103.39
- **total: $201.21**

### 15. Owner audit sheet

`results/scored_v2/owner_audit_sheet.csv`: 30 random judged rows (seed 20261211), 16 judge-filter disagreements (judge calls a decline wrong with a product the filter did not list), 1 audit finding(s) = 47 rows.
