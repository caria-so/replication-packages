# Check 2: judge quotes "not found verbatim", recounted after normalisation

No API calls. Script `analysis/check_quote_recount.py`; per-quote table `quote_events.csv`. Frozen files are read only.

## What was counted

The flag is `quote_ok = n` in the judge files (`judged_*_constraints.csv`, `judged_*.csv`, `final_judged.csv`, `rejudge_*.csv`, `spotcheck_decline_correct.csv`, `filter_audit.csv`). The check at judge time (`harness/judge.py`, `quote_ok`) is `norm(quote) in norm(evidence)` with norm = case-fold and whitespace collapsed; the evidence is the page text the judge was shown plus the tool results it received (`harness/judge2.py`). **Curly quotes were not normalised at judge time.** The tool results are not stored, so the judge-time evidence cannot be rebuilt exactly; each quote is tested against a superset built from the saved records (the cited page's `page_text` with the full description and its `get_product` JSON, then every other page of the shop). A quote counts as found after normalisation if it occurs on the cited page, or, failing that, on another page of the same shop (marked, because then the judge quoted a page other than the one it named).

New normalisation: curly, low and angle quotes to straight quotes; non-breaking and other Unicode spaces, tabs and line breaks to one space; case-folding. Extra tier (information only, not counted): dashes, JSON escapes, splitting at `...`, spacing around `:` and `|`.

## Counts

Quotes in the files: 1324 rows with a non-empty quote (the same quote can sit in several files: a first-pass row, its re-judge, and `final_judged.csv`).

| file | quotes | flagged `n` (before) | a: found only with the new normalisation | b: on the saved page under the old rule too | c: only on another page | still not found (after) | `y` rows no longer found |
|---|---|---|---|---|---|---|---|
| `judged_bagnodistile_constraints.csv` | 50 | 1 | 1 | 0 | 0 | 0 | 0 |
| `judged_bagnodistile.csv` | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| `judged_deghi_constraints.csv` | 135 | 1 | 0 | 0 | 0 | 1 | 0 |
| `judged_deghi.csv` | 29 | 3 | 0 | 0 | 0 | 3 | 0 |
| `judged_dwelli_constraints.csv` | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| `judged_dwelli.csv` | 17 | 2 | 2 | 0 | 0 | 0 | 0 |
| `judged_ikea_constraints.csv` | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| `judged_ikea.csv` | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| `judged_inbagno_constraints.csv` | 120 | 0 | 0 | 0 | 0 | 0 | 1 |
| `judged_inbagno.csv` | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| `judged_iperceramica_constraints.csv` | 147 | 7 | 6 | 0 | 0 | 1 | 0 |
| `judged_iperceramica.csv` | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| `judged_jobagno_constraints.csv` | 112 | 0 | 0 | 0 | 0 | 0 | 0 |
| `judged_jobagno.csv` | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| `judged_obi_constraints.csv` | 107 | 0 | 0 | 0 | 0 | 0 | 0 |
| `judged_obi.csv` | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| `final_judged.csv` | 225 | 3 | 0 | 3 | 0 | 0 | 0 |
| `rejudge_rules.csv` | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| `rejudge_declines_correct.csv` | 83 | 0 | 0 | 0 | 0 | 0 | 0 |
| `rejudge_declines_unverifiable.csv` | 28 | 1 | 0 | 1 | 0 | 0 | 0 |
| `rejudge_declines_wrong.csv` | 33 | 1 | 0 | 1 | 0 | 0 | 0 |
| `spotcheck_decline_correct.csv` | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| `filter_audit.csv` | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1324 | **19** | **9** | **5** | **0** | **5** | 1 |

**Before: 19 flagged quote rows. After: 5 still not found, 14 found on the saved pages.** Of the 14: 9 are found only because of the new normalisation (curly versus straight quotes, spaces, case); 5 are found on the saved cited page already under the old rule (the flag then came from the judge-time evidence, not from the characters); 0 only on another page. Counted once per distinct (shop, page, quote): before 11, after 4 still not found, 7 found.

Rows with an empty quote column and `quote_ok = n` (answer rows: the flag is the AND over the rule quotes): 16; of them 12 have every flagged rule quote found after normalising, 4 still have at least one rule quote not found, 0 have no flagged per-rule quote in the files (flag from a quote since replaced or not stored). Rows: `composite_rows.csv`.

## Flagged quotes that are now found

| file:line | shop | rule | category | quote (start) |
|---|---|---|---|---|
| `judged_bagnodistile_constraints.csv`:44 | bagnodistile_s2 | tipo | a: found only with the new normalisation | Canalina doccia acciaio piastrellabile Griglia piastrellabile e regolabile "DOUBLE FACE" t |
| `judged_dwelli.csv`:38 | dwelli_s2 | — | a: found only with the new normalisation | 3 vie d'uscita : per la gestione separata di soffione, doccetta e getti |
| `judged_dwelli.csv`:98 | dwelli_s2 | — | a: found only with the new normalisation | 3 vie d'uscita : per la gestione separata di soffione, doccetta e getti |
| `judged_iperceramica_constraints.csv`:23 | iperceramica_s2 | installazione | a: found only with the new normalisation | munito di un sistema piastra per l'ancoraggio a muro in alluminio |
| `judged_iperceramica_constraints.csv`:40 | iperceramica_s2 | collo girevole | a: found only with the new normalisation | Rubinetto G3/4'' passo rapido per WC, soluzione pratica e funzionale per il controllo dire |
| `judged_iperceramica_constraints.csv`:41 | iperceramica_s2 | compatibilità lavabo | a: found only with the new normalisation | Rubinetto G3/4'' passo rapido per WC, soluzione pratica e funzionale per il controllo dire |
| `judged_iperceramica_constraints.csv`:42 | iperceramica_s2 | tipo | a: found only with the new normalisation | Rubinetto G3/4'' passo rapido per WC, soluzione pratica e funzionale per il controllo dire |
| `judged_iperceramica_constraints.csv`:74 | iperceramica_s2 | aggancio su vetro | a: found only with the new normalisation | appendibile sia in docce dal classico profilo in metallo che in docce "walk in" con il sol |
| `judged_iperceramica_constraints.csv`:75 | iperceramica_s2 | fissaggio senza forare | a: found only with the new normalisation | appendibile sia in docce dal classico profilo in metallo che in docce "walk in" con il sol |
| `final_judged.csv`:135 | deghi_s2 | — | b: on the saved cited page under the old rule too | Altezza modulo WC: 82 cm |
| `final_judged.csv`:656 | dwelli_s2 | — | b: on the saved cited page under the old rule too | Altezza: 30 cm |
| `final_judged.csv`:716 | dwelli_s2 | — | b: on the saved cited page under the old rule too | Altezza: 30 cm |
| `rejudge_declines_unverifiable.csv`:14 | dwelli_s2 | — | b: on the saved cited page under the old rule too | Altezza: 30 cm |
| `rejudge_declines_wrong.csv`:7 | deghi_s2 | — | b: on the saved cited page under the old rule too | Altezza modulo WC: 82 cm |

## Still not found after normalisation (listed in full)

### `judged_deghi_constraints.csv` line 140: deghi_s2 / `ee0f` / configurazione apertura

- page: https://www.deghi.it/box-doccia-70x100-cm-lato-fisso-specchiato-con-battente-e-profilo-cromo-200h-artego-duo (page found in the saved records: True)
- quote, verbatim from the file: `Apertura: Battente | Dimensione Entrata: 88 cm`
- the quote cut at `...` and ` | ` into pieces, each tested on the cited page (new normalisation): `Apertura: Battente` -> found; `Dimensione Entrata: 88 cm` -> found
- lines of the cited page that contain the quote's first word: `Apertura: Battente` // `Sistema di apertura: Maniglia` // `description: …istiche Serie Artego Duo Altezza 200 cm Apertura Battente Dimensione 70 x 100 cm Reversibile Sì - (100 x 70 cm) Regolabile Si Larghezza da - a 98,5 cm | 100,5 c…`
- found on the cited page with the extra tier (information only): False; on another page with the extra tier: no

### `judged_deghi.csv` line 2: deghi_s2 / `00dd`

- page: https://www.deghi.it/miscelatore-lavabo-alto-in-ottone-oro-spazzolato-mamba (page found in the saved records: True)
- quote, verbatim from the file: `Altezza bocca erogazione: 28 cm`
- the quote cut at `...` and ` | ` into pieces, each tested on the cited page (new normalisation): `Altezza bocca erogazione: 28 cm` -> NOT found
- lines of the cited page that contain the quote's first word: `Altezza: 28 cm` // `description: …spazzolato Azionamento Leva monocomando Altezza 28 cm Sezione Base Ø 5,5 cm Lunghezza canna 16,4 cm Materiale Ottone Installazione Monoforo Attacchi G3/8" Scari…`
- found on the cited page with the extra tier (information only): False; on another page with the extra tier: no

### `judged_deghi.csv` line 62: deghi_s2 / `00dd`

- page: https://www.deghi.it/miscelatore-lavabo-alto-in-ottone-oro-spazzolato-mamba (page found in the saved records: True)
- quote, verbatim from the file: `Altezza bocca erogazione: 28 cm`
- the quote cut at `...` and ` | ` into pieces, each tested on the cited page (new normalisation): `Altezza bocca erogazione: 28 cm` -> NOT found
- lines of the cited page that contain the quote's first word: `Altezza: 28 cm` // `description: …spazzolato Azionamento Leva monocomando Altezza 28 cm Sezione Base Ø 5,5 cm Lunghezza canna 16,4 cm Materiale Ottone Installazione Monoforo Attacchi G3/8" Scari…`
- found on the cited page with the extra tier (information only): False; on another page with the extra tier: no

### `judged_deghi.csv` line 104: deghi_s2 / `bfb7`

- page: https://www.deghi.it/box-doccia-nicchia-140-cm-scorrevole-con-vetro-trasparente-e-profilo-cromo-195h-silent (page found in the saved records: True)
- quote, verbatim from the file: `Tipologia: Nicchia | Larghezza da - a: 140,5 cm | 137,5 cm`
- the quote cut at `...` and ` | ` into pieces, each tested on the cited page (new normalisation): `Tipologia: Nicchia` -> found; `Larghezza da - a: 140,5 cm` -> found; `137,5 cm` -> found
- lines of the cited page that contain the quote's first word: `Tipologia: Nicchia` // `description: …iture e configurazioni. Caratteristiche Tipologia Nicchia Larghezza 140 cm Altezza 195 cm Serie Silent Apertura Scorrevole Installazione Reversibile Si Regolabi…`
- found on the cited page with the extra tier (information only): False; on another page with the extra tier: no

### `judged_iperceramica_constraints.csv` line 140: iperceramica_s2 / `dd4c` / dimensioni massime

- page: https://www.iperceramica.it/it/ita/catalogo/neptum-box-doccia-1a-sc-p2f-80x120 (page found in the saved records: True)
- quote, verbatim from the file: `PROFONDITA' (cm): 80 ... LARGHEZZA (cm): 120 ... ALTEZZA (cm): 190`
- the quote cut at `...` and ` | ` into pieces, each tested on the cited page (new normalisation): `PROFONDITA' (cm): 80` -> found; `LARGHEZZA (cm): 120` -> found; `ALTEZZA (cm): 190` -> found
- lines of the cited page that contain the quote's first word: `PROFONDITA' (cm): 80`
- found on the cited page with the extra tier (information only): True; on another page with the extra tier: no


## Reading the result

- **Category a (9 rows)**: the quote has a straight apostrophe or quotation mark where the saved page has a curly one; the judge-time check did not normalise quotes, so these are formatting misses, not invented text. Checked one feature at a time on the cited page: the quote mapping alone finds 9 of the 9; the non-breaking and other Unicode spaces alone find 0; whitespace collapsing and case were already part of the old rule.
- **Category b (5 rows: `Altezza: 30 cm` on the Dwelli Bongio Gio3 page, `Altezza modulo WC: 82 cm` on the Deghi Omega 12 module)**: the string is in the page text of the saved page under the old rule too. In the `get_product` result that the judge's tool returns, the spec table is a JSON object, so the same fact reads `"Altezza": "30 cm"` (checked for both pages), not `Altezza: 30 cm`. The most likely cause is that the judge quoted from a tool result in the `label: value` form of the page text without that page text being in its evidence. This is an inference from the formats; the judge-time evidence is not stored.
- **Still not found (5 rows, 4 distinct quotes)**: see the list above. Three of them are two or three real lines of the page joined by the judge with ` | ` or `...` (each piece is on the page); they are not a contiguous substring. `Altezza bocca erogazione: 28 cm` (two first-pass rows, Deghi Mamba oro) is not on the page: the page says `Altezza: 28 cm` and the words `bocca erogazione` are not there.
- Rows that stay in the list are quotes that are not a contiguous substring of any saved page text of the shop under the owner's normalisation. The extra tier says whether a further, non-requested normalisation (dashes, JSON escapes, `...` as a gap between segments) would find them; this is not applied to the count.
- A quote found only on another page of the shop is counted as found but marked: the page the verdict names is not the page that holds the words.
