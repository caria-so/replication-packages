# Experiment One — study protocol (source of truth)

Nov 12, 2026 · @Federico Caria

This is the single reference for how Experiment One is run, scored and reported. Where the runbook, the blog posts or older notes disagree with it, this document wins.

## Status

- **Version:** 0.2, draft. It becomes the pre-registration once the open decisions in the last section are closed and the request set is sealed.
- **What it governs:** design, scoring, reporting and limitations of Experiment One.
- **The runbook** (25 September 2026) is the planning history. Its locked decisions still hold unless this document says otherwise; changes are listed in the change log.
- **The blog posts** describe this protocol for lay readers. They may simplify, but never contradict it. When this document changes, the posts are updated to match.

## Construct, unit and retailers

**Construct.** Agent readiness for product discovery: the extent to which a retailer's public product information lets a fixed agent identify products that satisfy stated constraints, and describe them without asserting unsupported attributes.

**Unit of observation.** Retailer × request × repeat. Every retailer figure is an aggregate of these.

**Retailers.** Italian online retailers selling at least part of the bathroom category. A retailer is included when all of these hold:

1. it sells at least one bathroom sub-category (bathroom furniture, sanitaryware, taps, showers, baths, accessories) that can be bought online;
2. it ships to Italy, mainland and islands, from its Italian site;
3. its catalogue in that category exceeds the depth gate (threshold to be fixed: see open decisions);
4. robots.txt does not disallow product pages and sitemaps;
5. its catalogue is in Italian;
6. it can be measured with public data at catalogue depth: no bot wall that blocks crawling, and detectable product pages.

A retailer qualifies by selling **part** of the category. Which requests apply to it is decided per request (section on requests). The rule was written after the first retailer list existed; this is disclosed, and the rule is applied strictly to every later addition.

**Measured but excluded so far:** Leroy Merlin (bot wall at catalogue depth), ManoMano (bot wall), Amazon (no public sitemap; marketplace), Idrocentro (PDF catalogues only).

## Requests

**Sources.** Real buyers only: public forum posts, product Q&A on sites not in the study, the renovator form, and query patterns published by assistant vendors. No source may supply more than 30% of the pool. Requests written by anyone who has seen the catalogues or the coverage gaps go to the development set, never the production set.

**Refactoring.** Minimal and logged. The buyer's words are kept for every constraint, vague terms are never resolved, no constraint is added, one product per request, advice-only posts are excluded. Each record keeps the original text, the refactored text and what was cut. A second person checks that no constraint was added or removed.

**Coding.** A second person, blind to the catalogues, codes each candidate on: constraint count; predicate type (equality, numeric range, availability, negation, relation); where the needed fact lives (product record, variant, policy page, external datasheet, buyer's possession); dependency; buyer type (consumer or trade); follow-up type.

**Count.** Target 30, minimum 24, fixed on a date set in advance; the number drawn is recorded in the pre-registration with the reason. The pool should be about twice the final number.

**Coverage targets** for the drawn set: at least 5 negations, 6 relational, 5 variant choices with a price, 8 with the fact outside the product record, 10 with a follow-up turn; 22–24 consumer and 6–8 trade. Shortfalls are reported, never filled by writing new requests.

**Draw and sealing.** A script with a recorded seed draws the set to the targets, then seals a random third. The sealed file's SHA-256 goes into the pre-registration; it is opened only for the production run.

**Evaluation specs.** A domain expert writes, from the request text alone: the hard constraints and their tolerances, required claims, required output fields, k (default 5 when the request states none), and **which retailers the request applies to** (by the product types each sells). Follow-up turns are scripted here when the source supplied none.

## Instrument

**Index.** One per retailer, built from that retailer's full bathroom catalogue **as published**: product pages from its own bathroom navigation and sitemaps, stored raw, with records holding title, breadcrumb, price, availability, variants (including the page's own variant), structured data, spec pairs and description, each value with the surface it came from. No cleaning, no repair, no LLM at index time. Development indexes may be capped; **production indexes are not**. BM25 plus multilingual embeddings, hybrid by reciprocal rank fusion, versioned by hash.

**Tools.** Two only: `search(query, k)` and `get_product(id or SKU)`. Each run is bound to one retailer's index.

**Agent.** One open-weight model, pinned by digest for the study's life; one fixed system prompt, hashed per run; at most 12 tool calls. The final answer follows a fixed schema: products with id, URL, price, availability, variant label, each constraint with the value found and where, and claims; or a decline with a reason. Every message and tool call is logged; traces are the dataset.

**Temperature and repeats.**

| Phase | Temperature | Repeats |
| --- | --- | --- |
| development | 0 | 1 (runs are identical, so more add nothing) |
| production | 0.7 | 3, with fixed seeds 1, 2, 3 |

Repeats measure the agent's run-to-run variation, as a commercial assistant would show it. They are not independent observations of the retailer and are never counted as such.

## Scoring

**Verdicts.** Every returned product is checked on its own product page, constraint by constraint: PASS, FAIL or UNVERIFIABLE. UNVERIFIABLE is never folded into PASS or FAIL.

**Gold set.** Candidates for each request × retailer are pooled from retrievers not under test (BM25, dense, hybrid, external search) and judged against their product pages. A language model judges in bulk; a stratified human sample verifies it; the sealed requests are judged by humans only; a double-annotated sample measures agreement. Judgement sets are versioned, never edited.

**Assortment and findability are separated.**

| Measure | Definition | Reported |
| --- | --- | --- |
| Assortment coverage | share of applicable requests for which at least one product in the gold set satisfies every hard constraint | per retailer, not ranked |
| Answerable requests | applicable requests with at least one satisfying product | the denominator for the measures below |

**Primary measures**, always reported together, on answerable requests:

- **Task success:** the top k returned products include at least one product that is PASS on every hard constraint, or exactly k such products when the request asks for k.
- **Constraint precision:** among the top k returned, the share of products that are PASS on every hard constraint.
- **Normalised recall:** satisfying products among the top k ÷ min(k, number of satisfying products in the gold set). A request for three is fully met by three satisfying products, whatever the catalogue size.

On requests that are applicable but **not** answerable, the correct behaviour is to decline. Declines are scored separately as correct or wrong, and never enter the measures above.

**Per-constraint distribution.** PASS / FAIL / UNVERIFIABLE shares by attribute and predicate type, per retailer and for the category.

**Variant requests** are correct when the returned product satisfies every stated constraint, not when it matches one expected product.

## Reporting and ranking

Thirty requests support one ranked measure per retailer, not five. Each retailer faces only its applicable requests (likely about 20), and a dimension with about 5 observations per retailer has an interval near ±40 points at a 50% rate.

| Measure | Level | Basis |
| --- | --- | --- |
| Task success on answerable requests (constraint compliance) | **ranked**, per retailer | all applicable, answerable requests |
| Constraint precision, normalised recall | per retailer, not ranked | same requests |
| Handoff | per retailer | at least 100 random indexed products, no requests needed |
| Freshness | per retailer | the same 100+ products re-fetched at day 7 and day 14 |
| Structured vs visible mismatch | per retailer | the same 100+ products: schema.org price and availability against the visible page |
| Assortment coverage | per retailer, not ranked | applicable requests |
| Variant resolution, attributes and constraints (curve over constraint count), meaning, relations | category level; per retailer indicative only, unranked | pooled across retailers |

**Model.** Mixed-effects logistic regression on task success, with crossed random effects for retailer and request, so request difficulty is separated from retailer performance and noisy retailers are shrunk toward the mean. Covariate: log of the retailer's catalogue size in the request's sub-category. Results are reported unadjusted and adjusted.

**Tiers, not ranks.** Retailers are grouped into tiers. For every pair, the probability that one outperforms the other comes from a bootstrap over requests; where intervals overlap, the table says so.

**Detectable difference.** With about 20 applicable requests per retailer, only differences of roughly 30 percentage points in task success are reliably detectable. This is stated before the run.

**Always shown next to results:** catalogue size per sub-category, the number of satisfying products per request (gold size), and the number of applicable and answerable requests per retailer.

## Failure attribution and validity

Every failure is assigned to the **first** broken link in the chain, in one of three classes:

| Class | Examples | Counts against the retailer? |
| --- | --- | --- |
| instrument | index cap, record-building error, defective generated request | no; fixed and rerun |
| agent | the agent's text names a satisfying product but its submitted answer declines or names another (`text_json_conflict`); substituting a near value against its own text | no; rate published |
| retailer | the fact is missing, unverifiable, contradictory, or only in a place the agent could not use | yes |

For retailer-class failures, the leaf records **where** the needed fact lived (structured data, spec block, label line, description, title, PDF, separate page) or that it was absent. An unclassified bucket exists from the start and its size is published.

**Validity checks published with the results:**

- agent-caused failure rate (threshold for stopping: see open decisions);
- judge-versus-human agreement on the verification sample and on the sealed requests, separately; inter-annotator agreement;
- unique-positive contribution of each pooled retriever;
- external validity: failure structure compared with two commercial assistants restricted to each retailer's domain, on a subset of about 10 retailers.

## Related work

Prior studies of AI shopping agents mostly test **preference choice**: the agent picks among comparable products with no stated requirements. This study tests **constraint satisfaction**: the request carries hard constraints, so a wrong pick can be shown to be wrong. That difference decides how each body of work bears on ours.

| Work | What it tests | Finding | Bearing on this study |
| --- | --- | --- | --- |
| Kumar, A., Meincke, L., Shapiro, D., Mollick, L., Puntoni, S. and Mollick, E. (2026). [Prompting Science Report 6: Agentic Shopping is Complicated and Contingent](https://gail.wharton.upenn.edu/research-and-insights/technical-report-agentic-shopping/). Wharton Generative AI Labs, 27 August 2026. [SSRN 7355899](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7355899). | Six frontier models choose a fitness watch with no requirements, on a fixed grid (ACES), after prior sources (Reddit, Wirecutter, Strategist), in different orders, with a one-line user memory, and with sources delivered in one or several tool calls; 200 runs per condition at temperature 1 | Each layer of prior context shifts the choice, often by tens of points; effects depend on the model, on source order and on how tool results are packaged. Their conclusion for sellers: limited control | **Scope:** their task is preference choice; ours is constraint satisfaction, where hard constraints narrow the answer space (our GPT-5.5 draws give the same outcome on 37 of 42 pairs, 88%). **Seller control:** for constraint-driven requests, our failures trace to facts the retailer controls (not stated, or stated only in prose). **External validity:** our clean setup (no prior sources, no memory, fixed harness) is a best case; deployed agents see messier context. **Harness:** delivery format changes outcomes, as our description-field fix showed, so the harness is part of the instrument and is published with it |
| Allouah et al. (2026), ACES, the Agentic e-CommercE Simulator (cited by the report above; to read) | Agents buying from simple mock product grids | Purchases concentrate on a few modal products, with position biases and shifts across model versions | Supports fixing and versioning the agent, and reporting model version with every result |

To add here: the full citations, and any work on structured product data and agent retrieval (schema.org, product feeds) that bears on part II.

## Limitations

Written before the results, so they cannot be softened afterwards.

- **Not revenue.** The study measures whether an agent can satisfy stated constraints, not what closing the gap is worth.
- **Not a commercial assistant.** The agent is a fixed, reproducible instrument; agreement with commercial assistants is measured on a subset and will be imperfect.
- **One category, one country.** Bathroom products were chosen for their dense constraints, which tilts the sample toward technical goods.
- **Thirty requests describe a space of buyer needs, not an assortment.** Coverage figures are coverage of the request set.
- **Per-retailer results on single dimensions are indicative.** The request count supports one ranked measure and a category-level profile.
- **Catalogue size is a residual confounder.** Separating assortment from findability, normalising recall and adjusting for sub-category size reduce its influence without removing it.
- **Ranks are coarse.** Only differences of about 30 points are detectable per retailer; overlapping retailers share a tier.
- **Agent outputs vary.** Production figures are medians over three seeded runs, with intervals.
- **Where pooling ran shallow, recall is a lower bound,** labelled as such in the table.
- **Measurability excludes some retailers.** Shops that block catalogue-depth crawling (for example Leroy Merlin) cannot be measured with public data; their exclusion is itself reported.
- **The request set is frozen at version 1.0.** Later additions produce version 1.1 with everything restated.

## Open decisions

- [ ] Final request count: 30 or the minimum of 24, and the date it is fixed.
- [ ] Depth gate for retailer inclusion (minimum products in the category).
- [ ] Final retailer list under the inclusion rule, and whether Leroy Merlin gets one more crawl attempt.
- [ ] Annotation budget, after timing one full catalogue by hand.
- [ ] Thresholds still marked as placeholders in the runbook: agent-caused failure rate that stops the run (15%?), and judge-versus-human agreement below which bulk judgements are labelled provisional (0.7?).
- [ ] Named or anonymised retailers, and the length of the right-of-reply window.
- [ ] Scale-up: add one robustness condition (same requests and model, search results shuffled or delivered in a different format, 3 draws) to test whether constraint-driven shopping is more stable than the preference task in the Mollick report (see Related work). Optional.

## Change log

| Date | Change | Reason |
| --- | --- | --- |
| 2026-11-04 | Variant requests scored by constraints, not by one expected product | a request met by a different finish of the same product was marked wrong |
| 2026-11-04 | Development at temperature 0 with 1 repeat; production at 0.7 with seeds 1, 2, 3 | at temperature 0, repeats were identical and measured nothing |
| 2026-11-12 | Assortment coverage separated from findability; task success computed on answerable requests only | catalogue size inflated success for large retailers |
| 2026-11-12 | Recall normalised by min(k, number of satisfying products) | catalogue size depressed recall for large retailers |
| 2026-11-12 | One ranked measure; other dimensions at category level, indicative per retailer; tiers from a mixed model with crossed random effects | 30 requests cannot support five ranked dimensions per retailer |
| 2026-11-12 | Handoff, freshness and structured-vs-visible mismatch measured on at least 100 products per retailer | they need no requests and can support per-retailer intervals |