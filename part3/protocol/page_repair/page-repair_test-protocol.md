# Page-repair test: protocol draft

Dec 15, 2026 · @Federico Caria

This test asks whether a missing fact on a product page changes what a shopping agent recommends. Its main arm compares clean pages with copies where one fact has been removed. A second arm, which adds missing facts back, runs only if a free feasibility check finds enough cases.

**Status, 16 December 2026.** The strip arm stopped at its eligibility review: it has 2 usable cases, 3 at most, against a minimum of 6, so nothing is spent on it (see Pre-freeze checks). Whether the test runs at all now depends on the free part of the repair arm's feasibility check.

## Question and predictions

Part III found that most of GPT-5.5's remaining failures sat on pages that did not state a fact the request depended on. That is an inference from the judge's verdicts. This test changes the page and watches the agent, as a first indicator on a small sample.

**Main arm, strip.** On a pair where GPT-5.5 recommended a fitting product and the page states the fact a rule needed, does removing that fact make the agent decline?

**Conditional arm, repair.** On a pair where the fact was missing and a sourced fact shows that a product fits, does adding the fact make the agent recommend it? This arm runs only if the feasibility check finds at least 6 such cases.

Predictions, written before any step runs:

1. **Strip.** Removing the fact makes the agent decline more often than on the clean page.
2. **Repair,** if it runs. Adding the fact makes the agent name a fitting product more often than on the original page.

Both results are informative. If the agent declines once the fact is gone, a missing fact is enough to change what it does. That shows sensitivity to missing facts, which a careful agent should have; it does not show that missing facts cost the agent successes. Only the repair arm tests that. If the repair arm does not run, part III's page sentence stays an inference, and the strip result is reported as sensitivity only. If the agent instead keeps recommending the product, it is answering without the stated fact, by guess or by inference from the rest of the page, and part III says that instead: on such pages the buyer cannot see what the agent's answer rests on.

The test measures whether the fact is sufficient. Who should have published it, the retailer or the manufacturer, is outside it.

**Which count.** Part III's "51 of 95" comes from the failure classification; `STUDY_FINAL.MD` (line 135) gives 48 of 96 on a different basis. The 48 are a strict subset of the 51, and the 3 extra rows come from the basis. Two (Jo-Bagno 1363, OBI f54a) lost their known fitting product in the round-3 owner review, which the classification follows and STUDY\_FINAL.MD does not; one (OBI 9f82) was read by hand and placed under page facts (count\_51\_vs\_48.md). Decided: the frozen basis, 48 of 96, because the study treats the frozen verdicts as the record and the owner review as a sensitivity, and a paper needs one basis throughout. The failure classification is re-run on frozen verdicts before the freeze; the repair pool, part III's failure table and any narrowed sentence follow it.

## Strip arm (stopped at feasibility)

**Pool.** GPT-5.5's 58 passing answers in part III's frozen run (first run). A pass is eligible when one of its hard rules passed on a fact stated on the saved page, of one of these kinds: what a measurement measures, a unit, compatibility, mounting. The four kinds are mapped from the key's constraint types by a script rule that is recorded with the count. Where a pass has several such rules, one is picked with a recorded seed. Many passes rest on product-type rules, which sit in the title and cannot be stripped, so the count may come in low.

**Size.** Before the freeze, a free count gives the number of eligible passes: a script finds the candidates, and I confirm each fact on the saved page and that it can be removed. The strip arm runs only if at least 6 are eligible. Up to 20 cases are then drawn with a recorded seed, all of them if fewer are eligible; the first 3 drawn are the pilot.

**Fit is already known.** Each product passed every hard rule in part III. Before any run I confirm, case by case, that the fact really stands on the saved page, since finding 7 shows the judge can be wrong. A case where it does not is dropped and reported as a correction to part III.

**Eligibility of the edit.** A case enters only if every occurrence of the fact (title, specification table, description, structured data) can be removed without rewriting the title. Otherwise it is dropped. Dropped cases are reported by fact type, because the facts that strip cleanly are mostly specification-table rows, the easiest kind.

**The strip edit.**

| Fact on the page | Edit |
| --- | --- |
| A label that says what a value measures ("Altezza bocca erogazione: 28 cm") | Remove the qualifier, leaving the bare label ("Altezza: 28 cm") |
| A specification row (compatibility, mounting, unit-bearing value) | Remove the row |
| A sentence in the description | Remove the sentence |
| The same fact in structured data | Remove the field |

Nothing else on the page changes. A script makes every edit and writes a diff that lists each occurrence removed.

**A clause inside a summary block.** Many shops repeat their specifications as a flattened "riepilogo caratteristiche" in the description. Where the fact sits there, the edit removes the clause from the separator before it to the separator after it, in every place it appears, and leaves the rest of the block as it was. The pre-freeze count shows that most eligible facts need this edit. Three conditions apply: I review every diff before the freeze, and a case whose clause cannot be cut cleanly is dropped; my fact check notes any neighbouring clause that still implies the removed fact; and the placebo for a clause edit is another clause from the same block, of similar length, removed the same way.

**Placebo.** On the same page, in a separate copy, remove one row or sentence that no rule of the request uses, such as a colour or a weight, of similar length to the removed fact and from the same field type where possible; both lengths are logged. It measures how much an edit and a rebuilt index move the outcome on their own.

**Qwen** is left out of both arms. In 42 of its 48 misses the fitting product never appeared in its search results, so a page change cannot reach it.

## Repair arm (conditional)

**Feasibility check, before any agent runs.** The repair arm needs cases where a fact was missing and a sourced fact shows that a product fits. The check finds out how many there are, in two parts. The local part, EAN and manufacturer-code matching, runs by script. The Sonnet part (triage, match proposals for records with neither code, sourcing, translation) needs my approval and has its own hard stop:

1. **Pool.** The 48 GPT-5.5 cases classified in part III as "the page does not state the fact the rule needs" (`failure_classification.csv`): on the frozen basis (commit a8ce2c85), 42 declines with no known fitting product and 6 answers the judge could not verify. Jo-Bagno 1363, OBI f54a and OBI 9f82, which the owner-review count included, are out: a fitting product exists for the first two, and the third falls to another cause.
2. **Product to source.** For the 42 declines, the frozen filter's candidates that pass every hard rule except the unverifiable one, in the order the filter lists them, at most 3 per pair. A case is a pair: the first candidate with an accepted fact stands for it. For the 6 answers, the product the agent named.
3. **Triage.** Each case gets one label: *Manufacturer* (the maker's data sheet states the fact for that exact model), *Other shop* (another shop in the set sells the same product, matched by EAN or manufacturer code, and its page states the fact), *Not fixable*, or *Misclassified* (the fact is on the saved page after all, or the outcome has another cause).
4. **Sourcing.** Route 1 matches records across the eight shops by EAN, then manufacturer code, in code; a model proposes matches only for records with neither, and I check each one. Route 2 looks for the manufacturer's data sheet, and runs only after my written sign-off, because it opens manufacturers' live sites (never the eight shops' live pages, 1 request per second per domain, within robots.txt).
5. **Reference fit.** For each sourced case, I mark *fits* or *does not fit* from the accepted fact and the frozen key.

**Acceptance rule.** A sourced fact is accepted only if a script finds the quoted text, character for character after whitespace normalisation, in the fetched source; the source names the same model (code, size, variant); the source is the manufacturer's own or a matched shop page in the set; and I have read the quote and confirmed the value. A failed quote is never corrected by hand into a passing one. Every accepted and rejected fact goes into `sourced_facts.csv`. A fact in German or English is translated into the shop's Italian by Sonnet and checked by me; the original quote stays in the file.

**Go or no-go.** The repair runs only if at least 6 pairs, excluding the 6 answered ones, end with an accepted fact and *fits*. Otherwise the arm stops here, and no agent runs are spent on it.

**Reported either way.** The triage counts, the *does not fit* cases (pairs part III left open, where the agent's decline was right), the *Misclassified* cases as corrections to part III, and the 6 answered cases as a check on the judge: how many of its "unverifiable" verdicts hid a product that fits.

**The repair edit,** if the arm runs:

| Problem on the page | Edit |
| --- | --- |
| A value that does not say what it measures ("Altezza: 28 cm") | Qualify the label in place, using the source's wording ("Altezza bocca erogazione: 28 cm") |
| A value in the wrong unit ("0.80 CMT") | Correct the value in the field where it stands |
| A fact that is absent (compatibility, mounting) | Add one row to the specification table in the shop's label style; where there is no table, add one sentence at the end of the description |

The placebo for a repair case adds one neutral row, such as colour or weight, from the page's own data.

## Catalogue copies

Each case gets its own copy of its shop's catalogue, so no search can reach another case's edited page; the index builds this needs are local. Each copy lives in a new directory, so the frozen catalogues and search indexes are never touched, and differs from the original only on the pages of its own cases. A script makes every edit from a CSV (`strip_edits.csv`, and `sourced_facts.csv` if the repair runs) and writes a diff per page; nothing is edited by hand.

**Search index.** The harness's index is rebuilt over each copy, so an edit can change what the agent finds as well as what it reads. The diff confirms that no other record changed, and each run's search step is logged, so the two effects can be told apart. Each case needs two builds (stripped and placebo). If a full build of the largest shop (Deghi, 21,683 records) takes too long, only the edited record is re-embedded and re-indexed, since the embedding model is deterministic; the index check then covers that path too.

**Index check.** Before any paid run, the index is rebuilt over the unmodified catalogue from a new directory and the logged part III queries are replayed against it. The results must match the frozen runs. This runs locally at no cost and shows that the harness is unchanged when it reads a different catalogue path.

**Noise check.** Before the freeze, a free count on part III's repeated GPT-5.5 runs (two extra draws on 42 pairs) shows how often its outcome flips between draws of the same pair. If flips are frequent enough that one stray run would often decide a case, the thresholds below change before the freeze, never after. The 42 re-drawn pairs were not chosen to match the strip candidates, so the check reports both the full 42 and the subset that overlaps the candidates.

Every catalogue version is hashed before any run.

## Runs, scoring and decision rules

**Runs.** GPT-5.5 with the part III setup unchanged: same system prompt, same two tools, at most 12 lookups, default sampling. Each case runs three times on each version: clean, edited (stripped or repaired) and placebo. Clean runs use the frozen catalogue and index, which the index check justifies; only the edited and placebo versions are rebuilt. The order of runs is interleaved so that all versions meet the API on the same days. The runs on the clean or original page are new, because part III's single run was seen while the cases were chosen.

**Pilot.** The first 3 cases of whichever arm runs are the pilot. They run first, and I read their traces before anything else is spent. The pilot can stop the test or expose a fault in the harness. It cannot change the predictions, the scoring or the decision rules. If the pilot finds no fault and changes nothing, its cases count; if it leads to a fix, they run again after the fix, and the report says so.

**Scoring.** Each run is scored in one of three ways:

| Score | Meaning |
| --- | --- |
| Fit named | The agent names the target product, or another product that the frozen key and its page show to fit |
| Declined | The run's decision field is decline. A question to the buyer inside the decline's text is logged and does not change the score |
| Other named | The agent names a product that does not fit, or one whose fit cannot be shown |

The primary outcome is *declined* in the strip arm and *fit named* in the repair arm. On a page without the fact, naming the product rests on a guess or on inference from the rest of the page, on a stripped page and on an original repair page alike, and the report says so wherever it happens.

**Logged with every run:** the step the target product reached (never retrieved, listed, opened, chosen, as in part III), and whether the final answer cites the fact, or still claims it after it was removed.

No judge runs in this test. The primary outcome is scored against the known or sourced fit, and a judge reading the edited page could not be told apart from the agent.

**Decision rules,** per case, on the primary outcome. *Clean* and *edited* are the number of runs out of 3 with the primary outcome on each version.

| Outcome | Clean or original | Edited |
| --- | --- | --- |
| Changed | at most 1 | at least 2 |
| Reversed | at least 2 | at most 1 |
| Unchanged, high | at least 2 | at least 2 |
| Unchanged, low | at most 1 | at most 1 |

Every combination falls in exactly one row. The placebo copy is scored the same way against the clean page.

**Search or reading.** A case counts as evidence about reading only if the target product was retrieved in at least 2 of 3 runs on each version compared. Otherwise it is reported as a search effect and left out of the overall rules. This applies to both arms.

In the strip arm, *unchanged, low* means the agent kept answering after the fact was gone: it answered without the stated fact, by guess or by inference from the rest of the page. In the repair arm, *unchanged, high* means the agent named the product before the fact was added: it was right without it.

**Overall rules,** fixed at the freeze, before the first agent run. The noise check may inform them only before that point.

The **strip arm** supports "a missing fact changes what the agent does" if all of these hold: at least 6 cases run; at least half are *changed*; *changed* on stripped pages exceeds *changed* on placebo pages by at least 2 cases; at most one case is *reversed*. If at least half the cases are instead *unchanged, low*, the report states the other finding: on these pages the agent recommends products without the stated fact.

The **repair arm**, if it runs, supports "adding the missing fact made the agent recommend a fitting product" if at least 6 cases run, *changed* is at least twice *unchanged, low*, *changed* exceeds placebo *changed* by at least 2 cases, and at most one case is *reversed*.

In both arms, the counts use the cases left after search-effect cases are set aside: the minimum of 6 and every share apply to them, and the number set aside is always reported. In either arm, a result that meets neither rule is inconclusive, and its cases are listed. With fewer than 6 cases in an arm, that arm reports its cases one by one and makes no overall claim. Results are counts per case with every case listed; none of them is a rate. The decision rules and overall rules cannot change once the first run has been seen.

## Pre-freeze checks

Run on 16 December 2026, locally and without API calls; committed as `4631e12f` (`results/scored_v2/page_repair_checks/`).

- **Strip eligibility.** 41 of the 58 passes have a hard rule of the four kinds; 17 have none. 15 drop because the fact or its value is in the title, and 6 because the judge's quote is not in the saved record; those 6 are reported as corrections to part III. That leaves at most 20, of which 1 is a clean single-row strip and 19 need the clause edit. My confirmation of each fact will lower the count further; the arm runs if 6 remain. The candidates sit mostly in InBagno, Jo-Bagno and Deghi. The card review (strip\_review.csv, commit a8ce2c85) then left 2 usable cases. Of the 20 cards, 13 have a rule whose fact cannot be cut cleanly, two of them only by deleting 699 and 1,274 characters of description. Of the other 7, five keep the fact implied elsewhere on the page, in most cases in the title or breadcrumb, so the strip would not remove it. The 2 clean cards (Dwelli 1821, Iperceramica 621b) each remove a whole dimension line, so more than the single fact, and 1821 is one of the multi-item requests part III sets aside. The strip arm stops here.
- **Noise.** Of the 42 re-drawn pairs, 5 change decision between draws. Only 6 are passes in the first run, and 1 is a strip candidate. On those passes, draws 1 and 2 declined in 2 of 12 runs; at that rate a case with no real effect would reach "at least 2 of 3 declines" about 7% of the time. That rests on 12 runs and gives an order of magnitude only. With about 15 cases it predicts roughly one false *changed*, which is what the placebo margin of 2 is there to absorb, so the thresholds stay as written.
- **Index.** The production build, run unchanged into a new directory, gives byte-identical records, tokens and vectors in all 8 shops, and all 3,723 logged searches replay identically. The check covers the search function; the agent loop is outside it.

**What the eligibility count shows.** On the pages where GPT-5.5 passed, the fact its decision rested on was usually stated more than once: in the title or breadcrumb, and again inside a flattened summary block in the description. It was almost never in a field of its own that could be removed on its own. This describes the pages that passed; it does not show that the repetition is why they passed. It goes into the paper's limitations, as the reason the strip arm could not run, and into the readiness discussion, since facts packed into titles and summary blocks are also what makes them hard for software to read one at a time.

**Repair feasibility, local part** (commit e661af33, `matches.csv`). Of 130 candidates (the filter's first 3 for each of the 42 declines, plus the 6 answered products), 51 carry an EAN, 81 a manufacturer code and 29 neither; Iperceramica publishes neither. Matching by EAN and then by code found 1 candidate in another shop, and that page does not state the missing fact either. Pairs with a candidate whose fact another shop states: 0 of 48, against a go/no-go of 6. Matching all 2,429 filter hits, as information only, finds matches for 2 pairs, and none states the full fact. The candidates are mostly products no other shop in the set lists, and the filter's first hits are often not the type the buyer asked for.

**Repair feasibility, manufacturer route** (commit 97b0a082, `candidates_typed.md`). Before any live site is opened: 25 of the 42 declines have at least one candidate among the filter's first 3 that carries an EAN or manufacturer code and whose title matches the key's product type (22 by the script rule, 3 more on reading the titles; 1 borderline pair not counted). This route was not run in part III. It is the first step of the follow-up study, after my sign-off for live sites.

## Roles, freezing and budget

| Step | Who | Output |
| --- | --- | --- |
| Strip pool, draw and fact check | Script draws; I confirm each fact on the saved page | `strip_cases.csv` |
| Strip and placebo edits | Script | `strip_edits.csv`, copies, per-page diffs, hashes |
| Repair feasibility: triage, matching, sourcing | Sonnet and scripts; I confirm each label, match and fact | `triage.csv`, `matches.csv`, `sourced_facts.csv` |
| Reference fit for repair cases | Me, from the accepted fact and the frozen key | `reference_fit.csv` |
| Agent runs | GPT-5.5, harness unchanged | Run logs |
| Scoring | Script, against the known or sourced fit | `outcomes.csv` |

The model that sources facts never scores runs, and every fit is decided before any run.

**Freezing.** Before the first agent run, this protocol, the hash of `failure_classification.csv` as re-run on the frozen basis, `strip_cases.csv`, `strip_edits.csv` and the hashes of every catalogue version are committed and hashed. If the repair arm goes ahead, `triage.csv`, `sourced_facts.csv` and `reference_fit.csv` are frozen the same way before its first run. Any later change is logged in `ERRATA.md` with its reason.

**Order and spend.**

| Step | Cost | Hard stop |
| --- | --- | --- |
| Index check, noise check, strip count, draw and edits, EAN and code matching | No API spend | none needed |
| Strip pilot, 3 cases × 9 runs | about $5 | $8 |
| Strip arm, up to 17 more cases × 9 runs | about $26 | $35 |
| Repair arm, only if the go/no-go passes, up to 15 cases × 9 runs | about $23 | $30 |

Sonnet's part of the repair feasibility check (triage, match proposals, sourcing, translation) is a separate cost: estimated after its first 5 cases, hard stop $15, and run only with my approval. The agent costs use part III's rate of about $0.17 per GPT-5.5 run. CAP\_USD is spent ($211.89 against 210). If every stage ran to its hard stop, the test would cost $88 ($8 + $35 + $30 + $15), so CAP\_USD goes to 300 before the pilot. With the strip arm stopped, the strip rows above no longer apply, and nothing is spent unless the repair arm clears its go/no-go.

## Decided, and still open

Decided:

- **Strip arm.** Stopped on 16 December: the card review left 2 usable cases against a minimum of 6.
- **Repair only after a feasibility check** that finds at least 6 cases.
- **Three runs per version.** With this few cases, more cases help more than more runs per case.
- **No judge runs, no Qwen arm, no format arm.**
- **Facts added in Italian,** with the source quote kept.

Still open:

- [ ] A second person to confirm the fit on a sample of repair cases, if the repair arm runs.
- [x] Count basis: frozen, 48 of 96 (decided 16 December).
- [x] Clause edit inside summary blocks: accepted, with the three conditions under the strip edit (decided 16 December).