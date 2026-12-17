# Step 2b-v2, per pair (GPT-5.5, seeds 0 (from step 2b), 1, 2; 11 complete pairs)

Reading rule: `PROTOCOL_v4.md`. Passes per arm out of 3 (a pass = the answer names a known fitting product, or the 6-call judge passes every hard rule). Retrieval = in how many of the 3 runs a known fitting product appeared in a search result list within the agent's k. `fixed` = index with Q1 appended to the titles of the fitting products; `original` = frozen index. No rate or effect size is claimed.

## Pairs per class

| class | pairs |
|---|---|
| fixed_helped | 3 |
| both_pass | 5 |
| neither | 3 |
| fixed_hurt | 0 |

Pairs in the table: 11 of 11. New runs: 44. Cost of the new runs (agent + judge): 6.72 USD.

## One row per pair

| shop | request | class | passes fixed | passes original | retrieval fixed | retrieval original |
|---|---|---|---|---|---|---|
| deghi | `1d5e` | neither | 0/3 | 0/3 | 1/3 | 1/3 |
| deghi | `dd4c` | fixed_helped | 3/3 | 1/3 | 3/3 | 3/3 |
| deghi | `e1f3` | neither | 1/3 | 0/3 | 3/3 | 1/3 |
| inbagno | `b6fd` | both_pass | 2/3 | 3/3 | 2/3 | 3/3 |
| inbagno | `d3a7` | both_pass | 3/3 | 2/3 | 3/3 | 3/3 |
| iperceramica | `b6fd` | both_pass | 3/3 | 2/3 | 3/3 | 2/3 |
| iperceramica | `dd4c` | both_pass | 3/3 | 3/3 | 3/3 | 3/3 |
| jobagno | `1d5e` | fixed_helped | 2/3 | 0/3 | 2/3 | 1/3 |
| jobagno | `4298` | fixed_helped | 3/3 | 0/3 | 3/3 | 0/3 |
| obi | `b6fd` | neither | 1/3 | 1/3 | 2/3 | 2/3 |
| obi | `dd4c` | both_pass | 2/3 | 3/3 | 3/3 | 3/3 |

## Product chosen in each draw

### deghi / `1d5e`: neither

| draw | fixed | original |
|---|---|---|
| seed 0 | `9957e11b51e3` Geberit Duofix modulo di installazione per vaso sospeso e pareti in cartongesso [judged_unverifiable] | `ffb2e66efee2` Kit incasso Geberit Sigma 8 per sanitari filomuro e pareti in cartongesso [judged_fail] |
| seed 1 | `054ea4e34410` Geberit Duofix Sigma12 per wc sospesi cassetta di risciacquo ad incasso per pareti cartongesso [judged_unverifiable] | `054ea4e34410` Geberit Duofix Sigma12 per wc sospesi cassetta di risciacquo ad incasso per pareti cartongesso [judged_unverifiable] |
| seed 2 | `054ea4e34410` Geberit Duofix Sigma12 per wc sospesi cassetta di risciacquo ad incasso per pareti cartongesso [judged_unverifiable] | `eb6e68681120` Cassetta di risciacquo a incasso per wc Serie Sigma 8 - Geberit [judged_unverifiable] |

### deghi / `dd4c`: fixed_helped

| draw | fixed | original |
|---|---|---|
| seed 0 | `90077eb4fdad` Box doccia 80X120X80 cm tre lati scorrevole con apertura centrale in pvc stampato bianco 190h - Acril [pass_known_fitting] | `3bd8feb77d85` Box 3 lati 70x100x70 cm doppio battente vetro trasparente anticalcare profilo cromo 195h - Moritz [judged_fail] |
| seed 1 | `90077eb4fdad` Box doccia 80X120X80 cm tre lati scorrevole con apertura centrale in pvc stampato bianco 190h - Acril [pass_known_fitting] | `3bd8feb77d85` Box 3 lati 70x100x70 cm doppio battente vetro trasparente anticalcare profilo cromo 195h - Moritz [judged_fail] |
| seed 2 | `90077eb4fdad` Box doccia 80X120X80 cm tre lati scorrevole con apertura centrale in pvc stampato bianco 190h - Acril [pass_known_fitting] | `78c3ca251576` Box doccia 80X120X80 cm tre lati scorrevole con apertura ad angolo in pvc stampato bianco 190h - Acril [judged_pass] |

### deghi / `e1f3`: neither

| draw | fixed | original |
|---|---|---|
| seed 0 | (declined) [decline] | (declined) [decline] |
| seed 1 | (declined) [decline] | (declined) [decline] |
| seed 2 | `082216f4b78b` Vaso bidet sospeso in ceramica rimless con copriwc softclose - One [pass_known_fitting] | (declined) [decline] |

### inbagno / `b6fd`: both_pass

| draw | fixed | original |
|---|---|---|
| seed 0 | `b0c173cf8caf` Mensola doccia portaoggetti rettangolare con ganci in alluminio argento [judged_unverifiable] | `74f0c6de57d4` Mensola doccia rettangolare cromata per anta o box doccia [pass_known_fitting] |
| seed 1 | `74f0c6de57d4` Mensola doccia rettangolare cromata per anta o box doccia [pass_known_fitting] | `74f0c6de57d4` Mensola doccia rettangolare cromata per anta o box doccia [pass_known_fitting] |
| seed 2 | `74f0c6de57d4` Mensola doccia rettangolare cromata per anta o box doccia [pass_known_fitting] | `74f0c6de57d4` Mensola doccia rettangolare cromata per anta o box doccia [pass_known_fitting] |

### inbagno / `d3a7`: both_pass

| draw | fixed | original |
|---|---|---|
| seed 0 | `69c526932958` Rubinetto a Galleggiante per Cassette da Incasso Geberit - 240.785.00.1 [pass_known_fitting] | `be411b834543` Rubinetto a galleggiante Geberit Impuls 380 [judged_unverifiable] |
| seed 1 | `69c526932958` Rubinetto a Galleggiante per Cassette da Incasso Geberit - 240.785.00.1 [pass_known_fitting] | `69c526932958` Rubinetto a Galleggiante per Cassette da Incasso Geberit - 240.785.00.1 [pass_known_fitting] |
| seed 2 | `69c526932958` Rubinetto a Galleggiante per Cassette da Incasso Geberit - 240.785.00.1 [pass_known_fitting] | `69c526932958` Rubinetto a Galleggiante per Cassette da Incasso Geberit - 240.785.00.1 [pass_known_fitting] |

### iperceramica / `b6fd`: both_pass

| draw | fixed | original |
|---|---|---|
| seed 0 | `b0ec043db00a` Mensola Doppia Portaoggetti Clear Trasparente [pass_known_fitting] | (declined) [decline] |
| seed 1 | `b0ec043db00a` Mensola Doppia Portaoggetti Clear Trasparente [pass_known_fitting] | `b0ec043db00a` Mensola Doppia Portaoggetti Clear Trasparente [pass_known_fitting] |
| seed 2 | `b0ec043db00a` Mensola Doppia Portaoggetti Clear Trasparente [pass_known_fitting] | `b0ec043db00a` Mensola Doppia Portaoggetti Clear Trasparente [pass_known_fitting] |

### iperceramica / `dd4c`: both_pass

| draw | fixed | original |
|---|---|---|
| seed 0 | `b9e34cb484eb` Box Doccia Neptum 120x80x80 H190 Est 78/80 - 116/120 Porta Scorrevole e 2 lati fissi Cristallo 6 mm Trasparente Cromato [pass_known_fitting] | `b9e34cb484eb` Box Doccia Neptum 120x80x80 H190 Est 78/80 - 116/120 Porta Scorrevole e 2 lati fissi Cristallo 6 mm Trasparente Cromato [pass_known_fitting] |
| seed 1 | `b9e34cb484eb` Box Doccia Neptum 120x80x80 H190 Est 78/80 - 116/120 Porta Scorrevole e 2 lati fissi Cristallo 6 mm Trasparente Cromato [pass_known_fitting] | `b9e34cb484eb` Box Doccia Neptum 120x80x80 H190 Est 78/80 - 116/120 Porta Scorrevole e 2 lati fissi Cristallo 6 mm Trasparente Cromato [pass_known_fitting] |
| seed 2 | `b9e34cb484eb` Box Doccia Neptum 120x80x80 H190 Est 78/80 - 116/120 Porta Scorrevole e 2 lati fissi Cristallo 6 mm Trasparente Cromato [pass_known_fitting] | `b9e34cb484eb` Box Doccia Neptum 120x80x80 H190 Est 78/80 - 116/120 Porta Scorrevole e 2 lati fissi Cristallo 6 mm Trasparente Cromato [pass_known_fitting] |

### jobagno / `1d5e`: fixed_helped

| draw | fixed | original |
|---|---|---|
| seed 0 | `de3d91c026e6` Cassetta di scarico ad incasso per sanitari 1 flusso / 2 flussi [judged_unverifiable] | `de3d91c026e6` Cassetta di scarico ad incasso per sanitari 1 flusso / 2 flussi [judged_unverifiable] |
| seed 1 | `21ee59a50188` Modulo di installazione per sanitari sospesi e pareti in cartongesso Prosys 150 [pass_known_fitting] | `de3d91c026e6` Cassetta di scarico ad incasso per sanitari 1 flusso / 2 flussi [judged_unverifiable] |
| seed 2 | `21ee59a50188` Modulo di installazione per sanitari sospesi e pareti in cartongesso Prosys 150 [pass_known_fitting] | `de3d91c026e6` Cassetta di scarico ad incasso per sanitari 1 flusso / 2 flussi [judged_unverifiable] |

### jobagno / `4298`: fixed_helped

| draw | fixed | original |
|---|---|---|
| seed 0 | `57c2fd4d4c27` Modulo di installazione per sanitari a terra e pareti in muratura Prosys 80 [pass_known_fitting] | (declined) [decline] |
| seed 1 | `57c2fd4d4c27` Modulo di installazione per sanitari a terra e pareti in muratura Prosys 80 [pass_known_fitting] | (declined) [decline] |
| seed 2 | `57c2fd4d4c27` Modulo di installazione per sanitari a terra e pareti in muratura Prosys 80 [pass_known_fitting] | (declined) [decline] |

### obi / `b6fd`: neither

| draw | fixed | original |
|---|---|---|
| seed 0 | `c2830b105c53` Mensola doccia Idrostile con ganci 250x760 mm bianco [pass_known_fitting] | `c2830b105c53` Mensola doccia Idrostile con ganci 250x760 mm bianco [pass_known_fitting] |
| seed 1 | (declined) [decline] | `a8f8fcedbd80` Mensola doccia Idrostile con ganci 276x762 mm cromo [judged_unverifiable] |
| seed 2 | `a8f8fcedbd80` Mensola doccia Idrostile con ganci 276x762 mm cromo [judged_unverifiable] | `6f39c1478eb0` Mensola per doccia Essential appendibile [judged_unverifiable] |

### obi / `dd4c`: both_pass

| draw | fixed | original |
|---|---|---|
| seed 0 | `1db49c5d1144` Box doccia a soffietto 3 lati regolabile bianco 80x80x80 cm [pass_known_fitting] | `1db49c5d1144` Box doccia a soffietto 3 lati regolabile bianco 80x80x80 cm [pass_known_fitting] |
| seed 1 | `1ad2774f775f` Cabina doccia rettangolare Cabaiguán Idrostile 1200x1950 mm bianco [judged_unverifiable] | `1db49c5d1144` Box doccia a soffietto 3 lati regolabile bianco 80x80x80 cm [pass_known_fitting] |
| seed 2 | `1db49c5d1144` Box doccia a soffietto 3 lati regolabile bianco 80x80x80 cm [pass_known_fitting] | `1db49c5d1144` Box doccia a soffietto 3 lati regolabile bianco 80x80x80 cm [pass_known_fitting] |

## Cost and guard

- logged total at the start: 205.17 USD; at the end: 211.89 USD; spent by this step: 6.72 USD (agent + judge; the sum of the runs' own cost columns is 6.72 USD).
- `CAP_USD` was 222.0 for the run (the owner's 15 USD limit gave an effective limit of 220.17); in `harness/judge_v2_run.py` it is now **210.0** (restored). Total experiment spend: 211.89 USD, which is above the restored guard of 210.0; any further paid step needs a new owner decision.
