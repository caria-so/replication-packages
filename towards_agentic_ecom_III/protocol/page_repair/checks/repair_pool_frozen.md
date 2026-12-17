# Repair pool on the frozen basis

No API call. `analysis/page_repair_pool_frozen.py`; rows in `repair_pool_frozen.csv`. The pool = GPT-5.5 (draw 0) rows with cause `P_facts` in `failure_classification_frozen.csv` (frozen verdicts, frozen fitting set, no round-3 override). Checked equal to the `STUDY_FINAL.MD` class "page does not state it" (`klass()`): identical sets.

## Size: **48** pairs (of 96 non-passing runs)

| group | pairs | what it is |
|---|---|---|
| declines with no known fitting product | 42 | `decline_unverifiable`, no fitting product in the frozen set; the judge could not confirm that nothing fits |
| unverifiable answers | 6 | `answer_unverifiable` on a pair with no fitting product in the frozen set; the agent named a product the judge could not verify |
| chosen and failed | 0 | a fitting product exists and was chosen but failed a rule: none on this basis (see OBI 9f82 below) |
| other | 0 | |

Round-3 view for comparison (`failure_classification.csv`): 43 + 7 + 1 = 51. Frozen basis: 42 + 6 + 0 = 48.

## Rows that were in the round-3 pool of 51 and are out now

| shop | request | outcome | round-3 step | frozen step | frozen cause | why it is out |
|---|---|---|---|---|---|---|
| jobagno | `645e` (1363) | decline_unverifiable | no_fitting_known | opened_not_chosen | A_strict (alt P_facts) | on the frozen verdicts a fitting product exists: `1b9b9d4d7c79` (Box Doccia angolare con lato fisso e porta battente lato muro SWING), from gpt_d1 `answer_pass`; gpt_d2 `answer_pass`. The round-3 review removed it, so round 3 called the page the cause; on the frozen basis the agent opened it and declined (step `opened_not_chosen`), so the row belongs to the agent side. |
| obi | `1d5e` (f54a) | answer_unverifiable | answered | opened_not_chosen | OTHER (alt P_facts) | on the frozen verdicts a fitting product exists: `475e8b88c90b` (Telaio incasso WC a parete Idrostile 510x1176 mm nero), from qwen `decline_wrong` (judge named the product). The round-3 review removed it, so round 3 called the page the cause; on the frozen basis the agent did not choose it (step `opened_not_chosen`), so the row belongs to the agent side. |
| obi | `b6fd` (9f82) | answer_unverifiable | chosen_failed | chosen_failed | OTHER (alt P_facts) | a fitting product exists on both bases (`c2830b105c53`, from qwen `decline_wrong` (judge named the product)) and the agent chose it; the answer judge returned `tipo: unverifiable`. It was a hand-read P_facts row; on the frozen basis it follows the rule instead (`OTHER`, alt `P_facts`), as `STUDY_FINAL.MD`'s `klass()` gives an unverifiable outcome on a pair with a fitting product to the agent. |

Out: 3 rows. The two the spec names: **Jo-Bagno `1363`** (request `fv1_645e9eea1363`, id ends 1363) and **OBI `f54a`** (request `fv1_1d5e879bf54a`, id ends f54a; its short code is `1d5e`).

## The pool, pair by pair

### Declines with no known fitting product (42)

| shop | request | filter hits | | judge: what is unverifiable |
|---|---|---|---|
| bagnodistile | `fv1_00ddbcc1d4e4` | 25 |  None of the candidate product pages state the spout height (altezza bocca erogazione) measurement; they describe mixers as "alto" or "prolungato" but do not specify whet… |
| bagnodistile | `fv1_8fe806494d1c` | 40 |  The candidate pages mention "MISCELATORE LAVELLO A PARETE BOCCA GIREVOLE CROMO GIGLIO CR8005" and "MISCELATORE LAVELLO a parete CON BOCCA ALTA CROMO NEFER CR77005U" whic… |
| deghi | `fv1_00ddbcc1d4e4` | 231 |  The Mamba series "Miscelatore lavabo alto" has an "Altezza 28 cm" (meeting the ≥28 cm requirement), is a "Miscelatore Lavabo alto" (for countertop basins), and has "Inst… |
| deghi | `fv1_33d6b2f14298` | 24 |  Several candidates (e.g., ESM-53A, ESM-5A, JDA-43T) are glass countertop basins with rectangular dimensions (53x35, 56x36, 46x33 cm), but none of the pages explicitly st… |
| deghi | `fv1_41fd5a45f923` | 10 |  The Stiletto canalina doccia products have "Sistema anti odori" (odour trap) and "Griglia fermadetriti integrata" (debris filter), but none of the pages state the instal… |
| deghi | `fv1_8fe806494d1c` | 39 |  The candidates show wall-mounted mixers (miscelatore a parete), but none of them explicitly state that the spout is swivel ("canna girevole" or "bocca girevole"). The ca… |
| deghi | `fv1_ad1cd1974500` | 613 |  Several candidates (e.g., WNG-IDTDN, LIR-IDTDN) are black thermostatic shower mixers with 3-way diverters for 3 outlets, but none of the pages explicitly state whether t… |
| deghi | `fv1_d0b2a35bc5ad` | 5 |  The 120 cm ceramic sinks (Valley, Tidy, Grove) meet width and material requirements, but their pages only state "Installazione: Incasso" without specifying whether they … |
| deghi | `fv1_da7bc9a1cce4` | 258 |   |
| deghi | `fv1_ef3a707e6822` | 21 |  None of the product pages explicitly state whether the electric towel radiator has a memory function that retains the "on" state after power interruption, or whether it … |
| dwelli | `fv1_46adf6c1a23b` | 2 |  The Kaldewei Xetis pages mention "rivestimento piastrellabile" (tileable cover) but do not explicitly state that the drain channel is square-shaped ("canalina quadrata")… |
| dwelli | `fv1_645e9eea1363` | 9 |  All candidates with 80x120 dimensions do not state on which side (short 80 cm or long 120 cm) the door/opening is located; the pages mention "porta battente" or "pannell… |
| dwelli | `fv1_8fe806494d1c` | 27 |  Several candidates (e.g., MIL09+UCS09, MIL36+UCS09, CAR95+UCS09) are wall-mounted mixers with swiveling spouts, satisfying rules 1 and 2. However, none of the pages stat… |
| dwelli | `fv1_971aa92bdd09` | 102 |  None of the candidate pages or search results explicitly state that the bathtub has a flat bottom (fondo piatto) suitable for standing to shower; this critical hard rule… |
| dwelli | `fv1_ad1cd1974500` | 184 |  Several 3-way shower mixers with black finish are available (e.g., Gessi Habito 70336 with "Black Metal PVD" variant, Geda Tibò GPO42 with "Nero Opaco"), but none of the… |
| dwelli | `fv1_e0831ca6fed5` | 43 |  Multiple candidates have 180x80 dimensions (meeting the size rule), but none of the pages explicitly state that the drain/inlet is positioned at the center of the tub; "… |
| inbagno | `fv1_1d5e879bf54a` | 104 |  None of the candidate pages state the total installation height required to verify compatibility with a 1200mm wall; the Oli 820 states H 82 cm (cassette only), but tota… |
| inbagno | `fv1_645e9eea1363` | 31 |  None of the candidate pages explicitly state which side (80 cm or 120 cm) has the door opening; they describe "porta scorrevole" or "doppio scorrevole" with "installazio… |
| inbagno | `fv1_81485122c470` | 3 |  The three candidates meet the requirements for type (piatto doccia), dimensions (75x120 cm), and slim profile (3 cm, filo pavimento), but none of the product pages state… |
| inbagno | `fv1_89947c3b6002` | 143 |  The candidates and search results show many termoarredi with horizontal tubes (scaletta design), but none of the product pages explicitly state whether the water connect… |
| inbagno | `fv1_971aa92bdd09` | 5 |  None of the candidate bathtub pages (Giada, Calypso, Ypsilon) state whether the bottom is flat or contoured; the hard rule "fondo piatto" cannot be verified from the ava… |
| inbagno | `fv1_ad1cd1974500` | 50 |  The best candidate (Artic Mariani 3 vie nero opaco) manages 3 outlets and has black finish, but the page does not state whether it can operate 2 outlets simultaneously; … |
| inbagno | `fv1_e0831ca6fed5` | 4 |  The Ypsilon 180x80 bathtub meets the dimension requirement (179.7 x 79.8 cm is within tolerance of 180x80), but its page does not state whether the drain is positioned a… |
| inbagno | `fv1_ef3a707e6822` | 35 |  The candidates with "Presa Shuko" (Schuko plug) do not mention any ON/OFF switch, which could mean they turn on automatically when plugged in, but the pages do not expli… |
| iperceramica | `fv1_00ddbcc1d4e4` | 51 |  The candidates shown are mostly shower columns, not basin mixers. The basin mixers found (Roma, Spartaco, Blur, Mamba) are described as "lavabo alto" for countertop basi… |
| iperceramica | `fv1_1d5e879bf54a` | 107 |  None of the candidate product pages state the total installation height dimension, which is required to verify compatibility with the 1200mm maximum height constraint; n… |
| iperceramica | `fv1_971aa92bdd09` | 14 |  Several rectangular 180cm bathtubs exist (e.g., Ideal Standard Connect Air, i.Life, i.Life Duo), but none of their pages state whether the bottom is flat or contoured/sl… |
| iperceramica | `fv1_ad1cd1974500` | 39 |  Several 3-way black mixers exist (e.g. Round 3 Vie Nero Opaco with "Doccia incasso 3+ vie"), but none of their pages explicitly state whether they can operate 2 outlets … |
| iperceramica | `fv1_dd9861086ec3` | 5 |  The Jacuzzi Essential 180x78 meets most hard rules (idromassaggio, pannello laterale, rettangolare, 2 cuscini) but the page does not state whether the drain is in a cent… |
| iperceramica | `fv1_e0831ca6fed5` | 7 |  The i.Life Duo 180x80 has the correct dimensions and its dual-backrest design suggests a center drain, but no candidate page explicitly states that the drain and inlet a… |
| jobagno | `fv1_8fe806494d1c` | 9 |  I found wall-mounted mixers (candidates 1-5) but none explicitly state that the spout is swiveling/rotating. The "Rubinetto lavabo canna girevole RADIUS MIX" products ha… |
| jobagno | `fv1_971aa92bdd09` | 15 |  Several rectangular 180 cm bathtubs exist (Sharm 180x80, BLANQUE 1880, BLANQUE 1810, MOLOKAI), but none of their pages explicitly state whether the bottom is flat or con… |
| jobagno | `fv1_ad1cd1974500` | 6 |  I found several mixers with 3 outlets (e.g., "Miscelatore incasso termostatico doccia con 3 uscite Serie Marvel" and "Miscelatore monocomando doccia incasso deviatore 3 … |
| jobagno | `fv1_dd9861086ec3` | 21 |  The best candidates (BLANQUE 1880 and BLANQUE 1915) meet most hard rules: rectangular shape, hydromassage available, side panel available, and "2 Poggiatesta marrone inc… |
| jobagno | `fv1_e0831ca6fed5` | 10 |  Several bathtubs with 180x80 dimensions exist (BLANQUE 1880, Sharm 180x80, APP 180x80, INKA 180x80), but none of their pages state whether the drain/inlet is positioned … |
| obi | `fv1_00ddbcc1d4e4` | 101 |  The GROHE Dice (candidate 12) has a total height of 30.2 cm and is described as for "lavabi da appoggio" with "beccuccio extra alto", but the page does not explicitly st… |
| obi | `fv1_621b498e6e30` | 2 |  Candidate 1 states "acciaio inox" structure but does not specify whether it is "lucido" (polished) or another finish; the hard rule requires "acciaio inox lucido" specif… |
| obi | `fv1_645e9eea1363` | 10 |  Multiple box doccia angolari 80x120 cm exist (e.g., SIXTY, Alxa, New Lisboa, Milano, Klara), but none of their pages state where the opening is located (on the short 80c… |
| obi | `fv1_971aa92bdd09` | 7 |  The Vasca Bali 180x80 cm is a rectangular bathtub with 180 cm length, but its page only mentions "texture sulla base" for safety without stating whether the bottom is fl… |
| obi | `fv1_b5e0890ccb76` | 8 |  The shop has several replacement rollers for shower cabins (rulli ricambio box doccia), but none of the product pages state compatibility with "Alto" brand shower cabins… |
| obi | `fv1_dd9861086ec3` | 6 |  None of the candidate whirlpool bathtubs mention a side panel (pannello laterale), central drain position (scarico centrale), or double cushions (doppio cuscino); these … |
| obi | `fv1_e0831ca6fed5` | 3 |  The candidates with correct dimensions (180x80 cm) do not state the position of the drain; none of the pages explicitly mention whether the drain is positioned at the ce… |

### Unverifiable answers (6)

| shop | request | filter hits | answered product | judge: what is unverifiable |
|---|---|---|---|---|
| deghi | `fv1_b9f7be165316` | 4 | Miscelatore termostatico doccia ad incasso in ottone con deviatore 6 … | funzionamento getti:unverifiable |
| ikea | `fv1_00ddbcc1d4e4` | 2 | SALLSJÖN Miscelatore bagno, leva superiore - nero XL | altezza bocca erogazione:unverifiable |
| inbagno | `fv1_8fe806494d1c` | 10 | Miscelatore lavello a parete cromato con canna girevole Lizzy | compatibilità lavabo:unverifiable |
| iperceramica | `fv1_9c0244723427` | 0 | Canalina Doccia Cut Ritagliabile 430-1200 mm Inox 316 | installazione pre-massetto:unverifiable |
| iperceramica | `fv1_b9f7be165316` | 0 | Miscelatore per Doccia Incasso con Deviatore 2-5 Vie Ottmel Quadro Mo… | funzionamento getti:unverifiable |
| iperceramica | `fv1_c1b6cfd03c88` | 5 | Parete Vasca Prizma Anta Scorrevole cm 100 H140 Est 58,7-98,1 Cristal… | posizione ingresso:unverifiable |

### Chosen and failed (0)

None.

