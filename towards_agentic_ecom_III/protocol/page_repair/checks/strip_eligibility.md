# Strip arm: free eligibility count

No API call, no live page: saved records (`harness/records/*_s2`) and the frozen per-rule verdicts. Script: `analysis/page_repair_strip_count.py`; rows: `strip_eligibility_rules.csv` (one per pass and hard rule), `strip_eligibility_per_pass.csv` (one per pass).

Pool: 58 GPT-5.5 (draw 0) `answer_pass` rows of `final_judged.csv`; all 58 were judged per hard rule.

## Result

| step | passes |
|---|---|
| passes in the pool | 58 |
| with at least one hard rule of the four kinds (measure, compatibility, mounting; unit counted in measure) | 41 |
| of those, with a rule whose fact is removable by the script's test (`table_only` or `removable_multi`) | **20** |
|   of which a clean strip exists (`table_only`: spec table or structured data only, value nowhere else) | 1 |
|   of which only a multi-place strip (`removable_multi`: value also in the description) | 19 |
| rule of the four kinds but dropped (`in_title`: fact or value in title or breadcrumb) | 15 |
| rule of the four kinds but the judge's quote is not found in the record (`not_located`, owner must read) | 6 |
| no rule of the four kinds (only type, budget, material, shape, opening, drain, finish ...) | 17 |

Protocol threshold: the strip arm runs only if at least 6 are eligible after the owner's confirmation. Script-level upper bound: **20**; clean-strip only (lower bound before owner reading): **1**. 
Passes with a `not_located` quote that the owner could still rescue: 6.

Rule rows by status (rules of the four kinds only): in_title 16, not_located 8, removable_multi 23, table_only 1.

Hard rules of the 58 passes by kind: compatibility 6, measure 34, mounting 8, other 107.

## By shop

| shop | passes | script-eligible |
|---|---|---|
| bagnodistile_s2 | 3 | 0 |
| deghi_s2 | 13 | 1 |
| dwelli_s2 | 4 | 2 |
| ikea_s2 | 1 | 0 |
| inbagno_s2 | 11 | 7 |
| iperceramica_s2 | 10 | 1 |
| jobagno_s2 | 11 | 8 |
| obi_s2 | 5 | 1 |

## Eligible rules by kind

| kind | rules |
|---|---|
| compatibility | 5 |
| measure | 15 |
| mounting | 4 |

## Where the fact sits (eligible rules)

| field(s) containing the quote | rules |
|---|---|
| description | 9 |
| description; spec table (label_line) | 5 |
| description; schema description | 3 |
| description; schema description; spec table (label_line) | 3 |
| spec table (spec_block) | 2 |
| schema description; spec table (label_line) | 1 |
| description; schema description; spec table (spec_block) | 1 |

## Caveats

- The kind of a rule comes from the key's constraint *name* by the recorded keyword table above; a name outside the table (for example `apertura`, `scarico nascosto`, `materiale`) is `other` and never a candidate.
- `script_eligible` is an upper bound for the freeze: the owner still reads each fact on the saved page. A judge quote that sits in a spec row can still be re-derivable from the rest of the page (family name, description wording); the scan covers the value (number+unit, or the quoted words), not a paraphrase.
- The strip candidates are 'passes where a stated fact decided a rule'. Whether the fact is *needed* (the agent could not have answered without it) is what the strip run measures.
