# Replay-and-fix: steps 1 and 2a under protocol v3 (interim; no API calls)

## Population (corrected section c)

42 model-pairs (Qwen 34, GPT-5.5 8), 34 unique pairs (8 in both models), 16 requests, 46 fitting products (38 unique). Left the population relative to v2: gpt_d0 deghi bfb7, gpt_d0 deghi d3a7, gpt_d0 deghi e1f3, gpt_d0 inbagno 41fd, gpt_d0 obi 9bf4, gpt_d0 obi dd4c. Entered: none.

## Step 1: class of each model-pair

Primary rule: each model's own k for the reference and control queries (agent queries at the logged k). Common k = 10: every hit test at k = 10 for both models.

| model | pairs | rule | instrument | agent search | text mismatch |
|---|---|---|---|---|---|
| Qwen2.5-32B | 34 | per-model k | 0 (0% [0, 10]) | 8 (24% [12, 40]) | 26 (76% [60, 88]) |
| Qwen2.5-32B | 34 | common k = 10 | 0 (0% [0, 10]) | 13 (38% [24, 55]) | 21 (62% [45, 76]) |
| GPT-5.5 (draw 0) | 8 | per-model k | 0 (0% [0, 32]) | 2 (25% [7, 59]) | 6 (75% [41, 93]) |
| GPT-5.5 (draw 0) | 8 | common k = 10 | 0 (0% [0, 32]) | 3 (38% [14, 69]) | 5 (62% [31, 86]) |

Text mismatch, per-model k: **32 model-pairs = 26 unique pairs**. Common k = 10: 26 model-pairs = 21 unique pairs. Pairs text mismatch at the model's k but found at k = 10: 6 (5 Qwen, 1 GPT-5.5); text mismatch at k = 10 but not at the model's k: 0. Wilson 95% intervals in brackets.

By shop, per-model k (text-mismatch model-pairs / the model's pairs; fixed shop order, counts only):

- Qwen2.5-32B: ikea 0/0, deghi 6/8, inbagno 7/8, obi 5/6, iperceramica 4/5, dwelli 1/1, jobagno 3/5, bagnodistile 0/1
- GPT-5.5 (draw 0): ikea 0/0, deghi 1/2, inbagno 2/2, obi 1/2, iperceramica 1/1, dwelli 0/0, jobagno 1/1, bagnodistile 0/0

### Replay check

69 logged agent searches of these pairs replayed: complete logged results identical 41/41, cut results prefix-identical 28/28. Replayed agent queries that hit a fitting product at the logged k: 0 (0 by construction of the population; asserted).

## Text-mismatch causes (protocol classes; deterministic record checks)

| cause | Qwen model-pairs | GPT-5.5 model-pairs | unique pairs | fitting products (per model-pair) |
|---|---|---|---|---|
| type_only_in_breadcrumb | 0 | 0 | 0 | 0 |
| different_type_word | 11 | 2 | 11 | 13 |
| fact_absent | 7 | 4 | 7 | 12 |
| other | 8 | 0 | 8 | 11 |

(pair cause = lowest-numbered cause among the pair's fitting products. A unique pair that is text mismatch for both models has the same products and the same cause.)

One example per cause (from the record):

- **different_type_word**: Q1 "cassetta di scarico incasso"; title "Geberit Combifix Omega 12 modulo per vaso sospeso per pareti in muratura"; breadcrumb "HOME > Bagno > Sanitari > Sistemi di Scarico > Moduli di installazione"; head word "cassetta" in title 0, breadcrumb 0, specs 0, description 1; Q2 tail "1200" all present: 0; buyer's term "cassetta" anywhere on the record: 1; own type word "Geberit".
- **fact_absent**: Q1 "mobile bagno da terra"; title "Mobile bagno a terra 120 cm bianco opaco cannettato con ante e top - Clark"; breadcrumb "HOME > Bagno > Mobili da bagno > Mobile a Terra"; head word "mobile" in title 1, breadcrumb 1, specs 1, description 1; Q2 tail "100" all present: 0; buyer's term "mobili" anywhere on the record: 1; own type word "Mobile".
- **other**: Q1 "colonna doccia"; title "Colonna doccia Glint di Jacuzzi - Rubinetteria con miscelatore termostatico"; breadcrumb "HOME > Bagno > Rubinetteria > Doccia > Colonne Doccia"; head word "colonna" in title 1, breadcrumb 1, specs 1, description 1; Q2 tail "" all present: n/a; buyer's term "colonna" anywhere on the record: 1; own type word "Colonna".

### Subclasses (post-hoc interpretation; the protocol classes above are the result)

Assigned by the fixed rule of PROTOCOL_v3 (item 5). Labelled interpretation: the bound/range test is a regex over the key's rule text, not a judgement of the product.

| subclass | Qwen model-pairs | GPT-5.5 model-pairs | unique pairs | fitting products |
|---|---|---|---|---|
| different_type_word | 11 | 2 | 11 | 13 |
| bound_range_value | 6 | 3 | 6 | 10 |
| fact_genuinely_absent | 1 | 1 | 1 | 2 |
| ranking_depth | 8 | 0 | 8 | 11 |

Caveats on the subclass rule (it is fixed, the rows are listed so that they can be checked): `c9e7` (Jo-Bagno, Qwen) matched the range test through the tolerance "99-101"; the buyer's number is a target with a tolerance there, not a limit, so a reading by hand would move it to fact genuinely absent (bound/range 5, genuinely absent 2 unique pairs). `4298` (InBagno): the product states 80 mm and the buyer's value is 8 cm, a unit difference. For ranking depth, 2 products are outside rank 200 on Q1, so "beyond k among same-type products" is not shown for them.

Examples and checks:

- **different_type_word** `1d5e` deghi: Q1 "cassetta di scarico incasso", product "Geberit Combifix Omega 12 modulo per vaso sospeso per pareti in muratu", breadcrumb "HOME > Bagno > Sanitari > Sistemi di Scarico > Moduli di installazione", head word in description 1, buyer's term "cassetta" on the record: 1
- **different_type_word** `1d5e` deghi: Q1 "cassetta di scarico incasso", product "Geberit Combifix Omega 12 modulo per vaso sospeso per pareti in muratu", breadcrumb "HOME > Bagno > Sanitari > Sistemi di Scarico > Moduli di installazione", head word in description 1, buyer's term "cassetta" on the record: 1
- **bound_range_value** `9bf4` deghi: Q2 value "100"; key rule "larghezza compresa 100-120 cm (intervallo indicato dal richiedente, nessuna tolleranza)"; product "Mobile bagno a terra 120 cm bianco opaco cannettato con ante e top - C"
- **bound_range_value** `4298` inbagno: Q2 value "8"; key rule "profondità ridotta, compatibile con parete di spessore al massimo 8 cm (limite rigido, nessuna tolleranza) (intonaco compreso)"; product "Cassetta di risciacquo per WC Grohe da incasso 80 mm"
- **bound_range_value** `c9e7` jobagno: Q2 value "100x90"; key rule "dimensioni 100 x 90 cm (±1 cm su ogni misura: 99-101 x 89-91 cm)"; product "Piatto Doccia Marmo Resina Rettangolare Tagliabile Larghezza 70|80|90 "
- **bound_range_value** `aa6d` obi: Q2 value "100 70"; key rule "dimensioni almeno 100 x 70 cm su ogni misura (limite rigido, nessuna tolleranza)"; product "Specchio Led Carol con profilo nero con mensola metallo 100x80 cm"
- **fact_genuinely_absent** `da7b` inbagno: Q2 value "scarico nascosto"; key rule ""; product "Piatto doccia filo pavimento Karen 80x150 resina pietra antracite"
- **ranking_depth** (11 products): rank on Q1 at depth 200: 20, 28, 34, 45, 81, 99, 123, 170, 273; products ahead that carry the type word in the title: 839 of 864 ahead; products outside rank 200 on Q1: 2.

## Step 2a: the Q1 type term appended to the title of the fitting products

- Index copies: 6 shops, 30 fitting products changed (title + Q1). Re-embedded unchanged records (20 per shop): minimum cosine with the carried vector 0.9999999. BM25 tokens of all unchanged records identical to the stored ones (asserted). Hashes in `index_fixed.sha256`.

Hits after the fix, by query source (text-mismatch model-pairs, per-model k). *agent*: at least one of the agent's own logged queries hits. *reference, not circular*: no agent hit, a hit from a reference query that does not contain the whole appended term. *reference, circular*: no agent hit and every hitting reference query contains the appended term (the fix wrote the query's own words into the title).

| model | text-mismatch model-pairs | hit after | agent's own queries | reference only, not circular | reference only, circular | no hit |
|---|---|---|---|---|---|---|
| Qwen2.5-32B | 26 | 11 | 4 | 2 | 5 | 15 |
| GPT-5.5 (draw 0) | 6 | 3 | 3 | 0 | 0 | 3 |
| all model-pairs | 32 | 14 | 7 | 2 | 5 | 18 |
| unique pairs (best source over the models) | 26 | 13 | 7 | 1 | 5 | 13 |

Of the 7 model-pairs with an agent hit after the fix, 7 have a hitting agent query that contains the whole appended term. The agent wrote that term itself, so these are not flagged; they show that the fix works when the agent already uses the type word, not that it would work with other words.

Hits of reference queries after the fix, per query (text-mismatch model-pairs): Q1 9, Q2 9, Q3 5; of the agent's own queries: 7 pairs.

By subclass (text-mismatch model-pairs; hit after / pairs; split by source):

| subclass | model-pairs | hit after | agent's own | reference, not circular | reference, circular | no hit |
|---|---|---|---|---|---|---|
| different_type_word | 13 | 8 | 4 | 2 | 2 | 5 |
| bound_range_value | 9 | 4 | 2 | 0 | 2 | 5 |
| fact_genuinely_absent | 2 | 0 | 0 | 0 | 0 | 2 |
| ranking_depth | 8 | 2 | 1 | 0 | 1 | 6 |

At common k = 10, 20 of the 32 text-mismatch model-pairs hit after the fix (any agent or reference query).

Best rank of the fitting product over the agent and reference queries (depth 200), text-mismatch model-pairs:

| best rank_200 | before | after the fix |
|---|---|---|
| 1-10 | 5 | 19 |
| 11-50 | 17 | 9 |
| 51-200 | 8 | 4 |
| none (outside 200) | 2 | 0 |

- agent queries (56): rank improved 40, worse 7; median improvement where both ranks exist 13 places (n=46)
- reference queries (96): rank improved 88, worse 2; median improvement where both ranks exist 30 places (n=74)
- control queries (36): rank improved 1, worse 2; median improvement where both ranks exist 0 places (n=36)
- control query (the original title) lost after the fix: [('qwen', 'deghi', 'c201', '1', '14')]

### Side effects: results of the original top k that dropped out of the new top k

| rows | queries | with at least 1 drop | results dropped | top-k slots | max per query |
|---|---|---|---|---|---|
| text-mismatch model-pairs | 152 | 35 | 43 | 935 | 2 |
| agent-search model-pairs on the same index copies | 39 | 3 | 8 | 225 | 4 |

## Step 2b: proposal (not run)

- Pairs: the unique pairs whose pair-level cause is **different type word**: **11** (deghi 1d5e, deghi dd4c, deghi e1f3, inbagno b6fd, inbagno d3a7, iperceramica b6fd, iperceramica dd4c, jobagno 1d5e, jobagno 4298, obi b6fd, obi dd4c). Two arms (fixed index, original index) at seed 0: **22 GPT-5.5 runs**. After the fix, 7 of these 11 pairs are reached by some query in step 2a; the rest the agent could only reach with queries I did not test.
- Agent cost: 97.82 USD over the scored run's GPT-5.5 calls = about 0.17 USD per run on average (8.44 tool calls per run). The frozen GPT-5.5 runs on these pairs used 6.45 tool calls on average, so about 0.13 USD per run; allowing longer runs when the product is found, up to 0.20 USD. 22 runs: **2.9 to 4.4 USD**.
- Judge (6-call, only for answers that do not name a known fitting product; declines are misses without a call): the frozen runs on these pairs answered in 8 of 11; about 16 to 22 answers to judge at 0.12 to 0.20 USD each: **1.9 to 4.4 USD**.
- Total: **about 4.8 to 8.8 USD**. The headroom under the 210 USD guard is 8.79 USD; the cap of the brief is 25 USD.
- Needs the owner's approval, and a decision on the guard if the upper end exceeds the headroom.
