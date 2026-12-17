# Repair declines with a coded candidate of the right product type

No API call. `analysis/repair_candidates_typed.py`; rows in `candidates_typed.csv`. The 42 declines of the frozen repair pool; candidates = first 3 hits of the frozen filter, in its order (as in `matches.md`). Coded = has an EAN or a manufacturer code (rules in `repair_local_match.py`). Type match = every content word of the key's `product_type` is found (whole word, in order) in the candidate's title.

## Count: **22 of 42 pairs** have at least one candidate that is coded and whose title matches the product type (script rule)

After my reading of the titles (`title_matches_read`; the corrections are listed at the end): **25 of 42**. Borderline, not counted: 1 more (Deghi `8fe8`: a set with a wall-mounted lavabo mixer).

Sensitivity, lenient type match (only the head noun, the first content word, must be in the title): 32 of 42. For reference: pairs with a coded candidate of any type 35; pairs with a type-matching candidate with or without a code 25. Candidates: 124, of which coded 98, type-matching (strict) 46.

## The pairs (after reading; `+read` = not matched by the script, added by my reading)

| shop | request | product_type | qualifying candidates (title; EAN / code) |
|---|---|---|---|
| bagnodistile | `00dd`  | miscelatore lavabo | #1 MISCELATORE LAVABO NIKKO Cromo CON BOCCA ALTA SENZA SCARICO (693059707985 / ZKK702) |
| deghi | `33d6`  | lavabo da appoggio | #1 Lavabo da appoggio 53x35 cm in vetro antracite - Esme (- / ESM53A)<br>#2 Lavabo da appoggio Ø 39 cm in vetro verde bosco - Esme (- / ESM3V)<br>#3 Lavabo d'appoggio in vetro 39x12h cm trasparente - Jeda (- / JDA39T) |
| deghi | `d0b2` +read | lavabo da incasso sottopiano | #1 Lavabo da incasso monoforo 120x50 cm bianco lucido - Valley (- / VAL25B)<br>#2 Lavabo da incasso 120x46 bianco lucido - Tidy (- / TDYL12B)<br>#3 Lavabo da incasso 120x39 cm in ceramica bianco lucido - Grove (- / GVE29) |
| deghi | `da7b`  | piatto doccia | #1 Piatto doccia 70 x 170 cm effetto pietra riducibile bianco - Zerium (- / ZRM717B)<br>#2 Piatto doccia 70 x 190 cm effetto pietra riducibile sabbia - Zerium (- / ZRM719S)<br>#3 Piatto doccia 100 x 140 cm effetto pietra riducibile grigio - Zerium (- / ZRM14G) |
| deghi | `ef3a`  | termoarredo elettrico | #1 Termoarredo elettrico 111x50 cm 500W presa shuko antracite - E-Todi di Lazzarini (- / 388139) |
| dwelli | `971a`  | vasca da bagno | #2 GSI Nubes Vasca da Bagno ad Incasso VASAND80 (- / VASAND80) |
| dwelli | `ad1c`  | miscelatore doccia incasso | #1 IB Batlo' miscelatore doccia incasso tre vie BI314 (- / BI314CC)<br>#2 IB Marmo miscelatore doccia incasso tre vie kit doccia MR314-1 (- / MR3141) |
| dwelli | `e083`  | vasca da bagno | #2 GSI Nubes Vasca da Bagno ad Incasso VASAND80 (- / VASAND80) |
| inbagno | `1d5e` +read | cassetta di scarico incasso | #1 Cassetta ad incasso sospeso Oli 820 ad azionamento pneumatico con doppio scarico (8054346071905 / 106282)<br>#3 Cassetta da incasso Oli74 Plus doppio scarico con placca wc nero Matt (8050391150206 / 103842) |
| inbagno | `645e`  | box doccia angolare | #1 Box doccia angolare 80x120 in vetro temperato serigrafato doppio scorrevole con  (8054346076382 / 106739) |
| inbagno | `8148`  | piatto doccia | #1 Piatto doccia in resina 75x120 rettangolare Karen pietra tortora (8059304727139 / 101568)<br>#2 Piatto doccia in resina 75x120 rettangolare Karen ardesia (8059304727719 / 101626)<br>#3 Piatto doccia in resina 75x120 rettangolare Karen bianco pietra (8059304726842 / 101539) |
| inbagno | `971a`  | vasca da bagno | #1 Vasca da bagno freestanding 180x87 per centro stanza modello Giada (8057635650478 / 102845)<br>#3 Vasca da bagno a parete 180x80 con pannelli bianco lucido e cuscino antibatteric (8052334101245 / 107247) |
| inbagno | `ad1c`  | miscelatore doccia incasso | #1 Miscelatore doccia ad incasso con deviatore nero opaco in ottone con leva monoco (8052334105267 / 107660)<br>#3 Miscelatore doccia a incasso con deviatore nero opaco  Erika (8050391151180 / 103950) |
| inbagno | `e083`  | vasca da bagno | #1 Vasca da bagno freestanding 180x87 per centro stanza modello Giada (8057635650478 / 102845)<br>#2 Vasca da bagno a parete 180x80 con pannelli bianco lucido e cuscino antibatteric (8052334101245 / 107247)<br>#3 Vasca da bagno idromassaggio 180x80 a 6 JET bianco lucido con cuscino antibatter (8052334101283 / 107251) |
| inbagno | `ef3a`  | termoarredo elettrico | #3 Termoarredo elettrico bianco 900w H180 x 50 interasse 45 cm (8052278919999 / 102798) |
| jobagno | `8fe8`  | miscelatore a parete | #1 Miscelatore monocomando lavabo incasso a parete RADIUS MIX (- / RM00071)<br>#2 Miscelatore monocomando lavabo incasso 18,5 a parete ACQUA (- / KEAC06151KI60035)<br>#3 Miscelatore monocomando lavabo incasso a parete BE215 ACQUA (- / KEAC061BE215KI60035) |
| jobagno | `971a`  | vasca da bagno | #2 Vasca da bagno Freestanding INKA 150 | 180 Acrilico (- / V385BL) |
| jobagno | `dd98`  | vasca idromassaggio | #2 Vasca idromassaggio Vittoria 200x90 Colacril (- / VIMAR20090) |
| jobagno | `e083`  | vasca da bagno | #1 Vasca da bagno Freestanding INKA 150 | 180 Acrilico (- / V385BL) |
| obi | `00dd`  | miscelatore lavabo | #2 Miscelatore lavabo Esmeralda con bocca girevole cromo (5908212057148 / -) |
| obi | `621b`  | sedile doccia | #1 Sedile - sgabello per doccia pieghevole bianco 48,2 x 15 cm (5907650835769 / -)<br>#2 Sedile - sgabello per doccia pieghevole nero 34,9 x 12,9 cm (5907650872863 / -) |
| obi | `971a`  | vasca da bagno | #2 Vasca da bagno da incasso rettangolare Cabaiguán 180 cm bianco in acrilico (5907650860549 / -) |
| obi | `b5e0` +read | rullo ricambio cabina doccia | #2 Rullo singolo box doccia vetro 6 mm Idrostile bianco (5908212016718 / -) |
| obi | `dd98`  | vasca idromassaggio | #1 Vasca Serena con sistema idromassaggio confort 150 x 70 cm (8435315511354 / -)<br>#2 Vasca Bali con sistema idromassaggio Comfort 180 x 80 cm (8435315511620 / -)<br>#3 Vasca Bali con sistema idromassaggio Comfort 160 x 70 cm (8435315511538 / -) |
| obi | `e083`  | vasca da bagno | #1 Vasca da bagno da incasso rettangolare Cabaiguán 180 cm bianco in acrilico (5907650860549 / -) |

## Added by the lenient reading only

| shop | request | product_type | candidate |
|---|---|---|---|
| bagnodistile | `8fe8` | miscelatore a parete | #1 MISCELATORE INCASSO DOCCIA C/Deviatore CROMO BETA NEW |
| deghi | `00dd` | miscelatore lavabo | #3 Lavabo sospeso o da appoggio 120 cm per doppio miscelatore Serie Smyle Square -  |
| deghi | `8fe8` | miscelatore a parete | #1 Set miscelatore lavabo e bidet canna a U con incasso doccia monocomando 11cm ner |
| deghi | `8fe8` | miscelatore a parete | #2 Set miscelatore lavabo a muro canna 20 e bidet con set incasso doccia termostati |
| deghi | `8fe8` | miscelatore a parete | #3 Set miscelatore lavabo a muro canna 20 con piastra e bidet con incasso doccia co |
| deghi | `ad1c` | miscelatore doccia incasso | #1 Set miscelatore lavabo a muro canna 20 cm e bidet con incasso doccia con deviato |
| deghi | `ad1c` | miscelatore doccia incasso | #3 Set miscelatore lavabo a muro canna 25 cm e bidet con incasso doccia con deviato |
| deghi | `d0b2` | lavabo da incasso sottopiano | #1 Lavabo da incasso monoforo 120x50 cm bianco lucido - Valley |
| deghi | `d0b2` | lavabo da incasso sottopiano | #2 Lavabo da incasso 120x46 bianco lucido - Tidy |
| deghi | `d0b2` | lavabo da incasso sottopiano | #3 Lavabo da incasso 120x39 cm in ceramica bianco lucido - Grove |
| dwelli | `645e` | box doccia angolare | #1 Jacuzzi Essential Bali Cabina Doccia Con Bagno Turco Multifunzione BAL12230120 |
| dwelli | `645e` | box doccia angolare | #2 Jacuzzi box doccia Hammam FRAME 120 |
| dwelli | `8fe8` | miscelatore a parete | #1 Cea Design Milo360 Miscelatore Lavabo 3 Fori + Parte ad Incasso MIL37+UCS10 |
| dwelli | `8fe8` | miscelatore a parete | #2 Cea Design Flag Miscelatore Lavabo 3 Fori + Parte ad Incasso FLG12+PTR02 |
| dwelli | `8fe8` | miscelatore a parete | #3 Cea Design Cartesio Miscelatore Lavabo Freestanding + Parte Da Incasso CAR04+INC |
| inbagno | `1d5e` | cassetta di scarico incasso | #1 Cassetta ad incasso sospeso Oli 820 ad azionamento pneumatico con doppio scarico |
| inbagno | `1d5e` | cassetta di scarico incasso | #2 Cassetta Geberit Sigma8 da incasso per wc a pavimento doppio scarico |
| inbagno | `1d5e` | cassetta di scarico incasso | #3 Cassetta da incasso Oli74 Plus doppio scarico con placca wc nero Matt |
| obi | `645e` | box doccia angolare | #1 Porta doccia SIXTY 80x120 vetro 6 mm trasparente H 190 cm |
| obi | `645e` | box doccia angolare | #2 Cabina doccia rettangolare Cabaiguán Idrostile 1200x1950 mm bianco |
| obi | `645e` | box doccia angolare | #3 Cabina doccia rettangolare Coliseo Idrostile vetro 6 mm 1200x2000 mm cromo |
| obi | `b5e0` | rullo ricambio cabina doccia | #2 Rullo singolo box doccia vetro 6 mm Idrostile bianco |

## My corrections to the script's title match

| shop | request | candidate | read as | why |
|---|---|---|---|---|
| deghi | `d0b2` | #1 Lavabo da incasso monoforo 120x50 cm bianco lucido - Valley | type matches | lavabo da incasso: the shop's word for it; whether it is sottopiano is the missing fact itself |
| deghi | `d0b2` | #2 Lavabo da incasso 120x46 bianco lucido - Tidy | type matches | same |
| deghi | `d0b2` | #3 Lavabo da incasso 120x39 cm in ceramica bianco lucido - Grove | type matches | same |
| inbagno | `1d5e` | #1 Cassetta ad incasso sospeso Oli 820 ad azionamento pneumatico con dopp | type matches | a built-in cistern for a suspended WC; the title says 'cassetta ad incasso' without 'di scarico' |
| inbagno | `1d5e` | #3 Cassetta da incasso Oli74 Plus doppio scarico con placca wc nero Matt | type matches | a built-in cistern; title omits 'di scarico' |
| obi | `b5e0` | #2 Rullo singolo box doccia vetro 6 mm Idrostile bianco | type matches | a single roller for a shower enclosure |
| obi | `971a` | #3 Pannello vasca da bagno acrilico 180x50 cm frontale | not the type | a front panel for a bathtub, not a bathtub |
| inbagno | `ad1c` | #2 Set miscelatori nero opaco lavabo bidet e doccia incasso con deviatore | not the type | a set of lavabo, bidet and shower mixers, not a shower mixer |
| deghi | `8fe8` | #2 Set miscelatore lavabo a muro canna 20 e bidet con set incasso doccia  | borderline, not counted | set with a wall-mounted ('a muro') lavabo mixer plus bidet and shower parts |
| deghi | `8fe8` | #3 Set miscelatore lavabo a muro canna 20 con piastra e bidet con incasso | borderline, not counted | same |
