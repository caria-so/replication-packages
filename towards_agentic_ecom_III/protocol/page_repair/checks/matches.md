# Repair feasibility, local part: EAN and manufacturer-code matching

No API call, no live page, no model. `analysis/repair_local_match.py`; every row in `matches.csv` (one row per candidate and matched page, plus one row per candidate with no match).

## Result

**Pairs with at least one candidate whose missing fact is stated on another shop's page: 0 of 48** (declines 0 of 42; answered 0 of 6). The go/no-go of the repair arm needs at least 6 pairs, not counting the answered ones.

| | count |
|---|---|
| pairs in the frozen repair pool | 48 (42 declines + 6 unverifiable answers) |
| candidates taken (declines: first 3 filter hits in the filter's order; answers: the named product) | 130 |
| candidates that carry an EAN / a manufacturer code / neither | 51 / 81 / 29 |
| candidates with a match in another shop (EAN, then code) | 1 |
| pairs with at least one matched candidate | 1 |
| pairs where a matched page states the missing fact | 0 |

## Matched candidates (protocol scope)

### inbagno · request `1d5e` · filter hit 2 of 104 (rank 2)
- Missing fact: total installation height at most 1200 mm, or compatibility with Pozzi Ginori Easy 02
- Candidate: Cassetta Geberit Sigma8 da incasso per wc a pavimento doppio scarico (https://www.inbagno.it/sistemi-di-scarico-e-accessori-sanitari/23742-cassetta-geberit-sigma8-da-incasso-per-wc-a-pavimento-doppio-scarico.html); brand Inbagno; EAN 8052278915816 (structured gtin); codes 102374 (spec 'Codice'); 109790001 (spec 'Codice Geberit')
- Matched by code: 109790001: spec 'Codice Geberit' here / spec 'Codice' there → **deghi**: Cassetta di risciacquo a incasso per wc Serie Sigma 8 - Geberit (https://www.deghi.it/geberit-cassetta-di-risciacquo-a-incasso-per-wc-a-pavimento-sigma-8-63-litri); brand Geberit; same brand: no
- Page states the fact: **no**
- Reading: none of the probe words occur anywhere on the matched page. Beyond that: this is a cistern for a floor-standing WC (wc a pavimento; the Inbagno page says it is not suitable for plasterboard walls), so the candidate already fails the rule for a suspended-WC cistern; the Deghi page lists a height of 61,5 cm for the cistern only, not a total installation height, and nothing on Pozzi Ginori Easy 02.

## Why the count is this low

Matching itself works: across the eight catalogues 2 EANs and 126 manufacturer codes occur in at least two shops. But the candidates in the pool are almost all products that no other shop in the set lists. Records carrying each identifier, per shop:

| shop | records | with an EAN | with a manufacturer code |
|---|---|---|---|
| bagnodistile | 642 | 631 | 564 |
| deghi | 21683 | 0 | 18223 |
| dwelli | 6595 | 0 | 5933 |
| ikea | 897 | 0 | 897 |
| inbagno | 7295 | 7295 | 7295 |
| iperceramica | 7619 | 0 | 0 |
| jobagno | 2407 | 74 | 2056 |
| obi | 10396 | 10396 | 0 |

Four shops carry an EAN (Bagno di Stile, Inbagno, Jo-Bagno for 74 records, OBI); Iperceramica has neither an EAN nor a code. The two shared EANs are Inbagno–OBI. The codes shared by two or more shops are, by shop pair: bagnodistile–deghi 7, bagnodistile–inbagno 27, deghi–inbagno 52, deghi–jobagno 1, dwelli–jobagno 39, dwelli–inbagno 3, inbagno–jobagno 1.

## Beyond the protocol's 3 candidates (information only, not counted)

Matching every filter hit of the 42 declines (2,429 hits) instead of the first 3 finds matched candidates for 2 further pairs (Inbagno `1d5e` and Inbagno `ad1c`; Inbagno `1d5e` also has the one protocol match above); rows in `matches.csv` with scope `information only`: 8.

- inbagno `1d5e` · filter hit 12 of 104 (rank 2); beyond the protocol's 3: Cassetta di risciacquo per WC Grohe da incasso 80 mm ↔ bagnodistile: NUOVA CASSETTA Incasso AV1 80 mm (code; same brand: yes); page states the fact: no
- inbagno `1d5e` · filter hit 12 of 104 (rank 2); beyond the protocol's 3: Cassetta di risciacquo per WC Grohe da incasso 80 mm ↔ deghi: Cassetta di sciacquo per wc 80 mm GROHE con montaggio a incasso (code; same brand: yes); page states the fact: no
- inbagno `1d5e` · filter hit 18 of 104 (rank 1); beyond the protocol's 3: Placca di azionamento Grohe Skate bianca per cassetta di scarico wc ↔ bagnodistile: PIASTRA SKATE COSMOPOLITAN Bianca (code; same brand: yes); page states the fact: no
- inbagno `1d5e` · filter hit 28 of 104 (rank 1); beyond the protocol's 3: Geberit Combifix Omega modulo con cassetta di scarico per installazion ↔ deghi: Geberit Combifix Omega 12 modulo per vaso sospeso per pareti in muratu (code; same brand: no); page states the fact: partial; spec Altezza modulo WC: “Altezza modulo WC: 82 cm”; Omega 12 module: the Deghi page gives the module height (82 cm), which the judge's earlier reading of the Oli 820 ('H 82 cm, cassette only') did not accept as the total installation height; Inbagno's own page already states 82 cm, so this height was not missing. Nothing on either page about Pozzi Ginori Easy 02 or its connection dimensions. Information only (hit 28 of 104). [2 probe hits, first one shown; others: des
- inbagno `1d5e` · filter hit 39 of 104 (rank 1); beyond the protocol's 3: Placca di azionamento Grohe Arena cromo per cassetta di scarico wc ↔ deghi: Placca Grohe per cassetta di scarico wc verticale Arena finitura croma (code; same brand: yes); page states the fact: no
- inbagno `1d5e` · filter hit 52 of 104 (rank 1); beyond the protocol's 3: Geberit Combifix Sigma8 modulo con cassetta di scarico per installazio ↔ deghi: Combifix Geberit per muratura Sigma 8 cm per vaso sospeso altezza 109  (code; same brand: no); page states the fact: partial; title: “Combifix Geberit per muratura Sigma 8 cm per vaso sospeso altezza 109 cm”; Combifix Sigma 8 module: the Deghi page states a height of 109 cm (title and specification row), which the Inbagno page does not; whether a module height counts as the total installation height (at most 1200 mm) is the owner's call. The second rule (compatibility with Pozzi Ginori Easy 02, or its connection dimensions) is not stated on the Deghi page. Information only (hit 52 of 104). [3 probe hits, first one shown; 
- inbagno `1d5e` · filter hit 89 of 104 (rank 1); beyond the protocol's 3: Sistema igienizzante Geberit Duofresh per cassette incasso Sigma 8 ↔ deghi: Sistema igienizzante bagno DuoFresh di Geberit per cassette incasso Si (code; same brand: no); page states the fact: no
- inbagno `ad1c` · filter hit 49 of 50 (rank 1); beyond the protocol's 3: Set doccia nero opaco completo di soffione tondo 20 cm, kit doccetta e ↔ dwelli: Nicolazzi Liberty Gruppo Doccia a Parete 1025_16 (code; same brand: no); page states the fact: no

## How to read the columns

- `page_states_fact`: `no` = none of the keyword probe's words occur anywhere on the matched page; `yes` = I read the probe hit and the quote states the fact for that exact product; `partial` = a probe hit that states something close to the fact or only part of the rules (the reading says what); only `yes` is counted. `UNREAD` would mean a hit not yet read.
- `quote_found_in_record`: the quote was checked as an exact substring (whitespace-normalised) of the saved record of the matched page.
- `same_brand`: brand strings of both records, compared loosely; `unknown` when one side has no brand field. Inbagno's `brand` field holds the shop's own name, so `no` there does not mean a collision (the matched Deghi pages are Geberit products and the code is Geberit's).
- Candidates come from the frozen filter, which over-includes: its first 3 hits are often not the product the buyer asked for. I did not re-rank them (protocol: the filter's order).
- Identifier rules are in the script's docstring. A shop's own article number is not used as a manufacturer code.
