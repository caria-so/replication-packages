# Pilot summary

- paper: section 3.1 (the sentence about the earlier test of the pipeline) and its footnote
- what it is: a test of the pipeline on 18 request texts at 4 shops, run before the main study; Qwen2.5-32B alone, temperature 0, one run per pair, same system prompt (v3) and 12-lookup limit as the main run
- **its requests, answer keys and judge all differ from the main run's, so its figure is not comparable with the results of the paper**
- inputs: `results/scored_v1.csv`, `results/scored_final_per_pair.csv` of the private repository (not released: they hold the pilot's request ids and answer text). This file holds counts only; the script is `analysis/build_smaller_facts.py` (function `pilot`)

## What was run

- date of the scored run: **18 November 2026**; hand check 19 November; judge v2 on 23 November; judge v2.1 on 24 November; audit closed 25 November 2026
- 18 requests (ids P01 to P26, not the main run's) x 4 shops = 72 runs of Qwen2.5-32B, model digest `9f13ba1299afea09d9a956fc6a85becc99115a6d596fae201a5487a03bdc4368`; system prompt v3 (sha256 `f21b1f4cd9bc36a1100420dd0c3e43ec70f15bfc826ac2d36ca57d9890593506`)
- pilot answer keys: sha256 `a8e5cc77aff88325a8b368b4b83ae109ab4bdf281b46ad4ef2e3bfd6d2a6cc30` (not the main run's keys)
- judge: `claude-opus-4-5-20251101`, temperature 0, prompt v2.1, with the owner's review as the audit column; the main run used its own keys and judge prompts (`setup/prompts/`)
- shops: IKEA, Mondo Convenienza, Deghi, InBagno (Mondo Convenienza was not one of the eight shops of the main run)

## Outcomes of the 72 runs

| shop | runs | answers | declines |
|---|---|---|---|
| IKEA | 18 | 3 | 15 |
| Mondo Convenienza | 18 | 3 | 15 |
| Deghi | 18 | 8 | 10 |
| InBagno | 18 | 8 | 10 |
| all | 72 | 22 | 50 |

## Scored pairs and passes (applicable pairs only, judge v2.1)

A pair is applicable when the shop sells the type of product asked for. An answer "passes" when the judge finds every hard rule of the key met on the product's page.

| shop | applicable pairs | answers | answers that pass | answers that fail a rule | unverifiable | wrong product | declines | declines correct |
|---|---|---|---|---|---|---|---|---|
| IKEA | 18 | 3 | 2 | 0 | 0 | 1 | 15 | 15 |
| Mondo Convenienza | 2 | 0 | 0 | 0 | 0 | 0 | 2 | 1 |
| Deghi | 18 | 8 | 5 | 1 | 1 | 1 | 10 | 6 |
| InBagno | 18 | 8 | 3 | 2 | 1 | 2 | 10 | 7 |
| all | 56 | 19 | 10 | 3 | 2 | 4 | 37 | 29 |

**Headline: 10 of 19 answers on applicable pairs passed every rule** (53%, 95% interval 32 to 73%, Wilson). 16 of the 72 pairs are not applicable (the shop does not sell the type; Mondo Convenienza has 3 answers among them).

With the owner's final marks in place of the judge's, answers that pass are the same (10 of 19); declines correct are 30 of 37 (judge: 29 of 37).

## Note

GPT-5.5 was also run on the same 72 pairs (three draws, judged on 23 and 24 November 2026) during the pilot work; the paper's pilot sentence reports only the Qwen figure above; the GPT-5.5 draws are not reported in the paper.
