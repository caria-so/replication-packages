# Replay-and-fix test: protocol v2 (committed before step 1)

Protocol v2 is `PROTOCOL.md` (v1, sha256 `d36675abf7052c4080b11f6ddad397897f22382b475d7ff3efdf82aa8f247506`, commit `e4c85a00`) with the changes below. Everything not named here is as in v1. Date: 2026-12-12. Reason: query review v2 by the owner and Claude, who read `reference_queries.csv` (v1) with the requests and the queries in view.

## Note on the query review (disclosure)

The query reviewer had seen fitting products for 5 requests (dd4c, da7b, 6eb1, 9bf4, bfb7) during earlier review; edits were restricted to request and key wording.

## Rules added for the reference queries

1. No prices in queries.
2. No query of fewer than 2 content words, except Q1.
3. Dimensions are written as a buyer would ("90 cm", "80x80").
4. Replacements use only words from the request or the key.

The reviewers' table was typed in as supplied (`make_reference_queries_v2.py`; nothing is generated) and checked against these rules without changing any query (`compliance_v2.txt`): no price, every Q2 and Q3 has at least 2 content words, every word is from the request or the key. Two entries write a dimension with spaces (`44cb` Q3 "mobile lavabo 90 x 40", `aa6d` Q2 "specchio 100 x 70 cm"); they stay as supplied, and the index tokenizer emits the joined token ("90x40", "100x70") for the spaced form as well, in addition to the loose numbers and "x".

## Files

- `reference_queries_v2.csv` replaces `reference_queries.csv` for steps 1 and 2a (same columns, same 18 requests, `request_text` copied from v1). `150d`: Q2 and Q3 are equal to Q1 (price dropped from Q2). `d3a7`: unchanged from v1. `dd4c` Q1 is "cabina doccia 3 lati" (v1: "cabina doccia a parete (3 lati)"). v1 stays in the repository for comparison.
- Step 1 and step 2a use the v2 queries only. v1 queries are not run.

## Clarifications of v1 (made before step 1, no retrieval result seen)

- The **value of Q2** in the "fact absent" cause is the Q2 text after Q1's words: its content words (non-function words, numbers included, a dimension such as "120x88" taken as the joined token and as its numbers). The value is "present" on a record when every such token occurs in the record's folded, stemmed text (title, breadcrumb, structured fields, spec pairs, variant labels, description). When Q2 equals Q1 (no tail: `150d`), there is no value and cause 3 does not apply (such a product with the head word in the title is "other").
- The **head word** of Q1 is the first word of Q1 that is not a function word (the list is in `make_reference_queries_v2.py`, plus "wc" counts as a content word). "All words of Q1" are all its non-function words.
- A word is "in" a field when its stem (the index's `tokenize`, applied to the word) is among the stems of the field's text.
- The **buyer's term** is the word of the request that `make_reference_queries.q3_phrase` matches to the head word of Q1 (same function as for v1 Q3; empty when none).
- The k rule, hit rule and rank depth are as in v1.

## Inputs

| file | sha256 |
|---|---|
| `replay_fix/reference_queries_v2.csv` | see `PROTOCOL_v2.sha256` |
| `replay_fix/compliance_v2.txt` | see `PROTOCOL_v2.sha256` |
| `replay_fix/make_reference_queries_v2.py` | see `PROTOCOL_v2.sha256` |

The sha256 of this file and of the three above are in `PROTOCOL_v2.sha256` and in the commit message.

## Changes

(none)
