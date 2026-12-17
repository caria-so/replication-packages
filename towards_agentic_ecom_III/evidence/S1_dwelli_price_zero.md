# S1: Dwelli, pages with a structured price of 0

- finding in the paper: section 6, smaller facts ("Price on request")
- claim: "1,334 of Dwelli's 6,595 product pages give a price of 0 in their structured data"
- inputs: the saved Dwelli records (`harness/records/dwelli_s2`) and their saved pages: **withheld**; hashes in `hashes/records_sha256.txt` and `hashes/raw_pages_sha256.txt`
- script: `analysis/build_smaller_facts.py` (function `s1`); runs only in the private repository. Counts only: no record, no URL, no page text in this file

## Counts

| | pages |
|---|---|
| saved Dwelli records (one per product page) | 6,595 |
| records with a price | 5,261 |
| records with no price (`price` is empty) | 1,334 |
| of those: main product node of the page's JSON-LD has an offer whose `price` is 0 | 1,334 |
| of those: any other case (no JSON-LD product, no offer, another price value) | 0 |
| records with a price although the JSON-LD offer says 0 (price taken from another source) | 8 |

Share of records without a price: 20.2%.

## How the counts were made

1. A record is one saved product page, built by the harness's record builder. The builder reads a JSON-LD offer price of 0 as *no price*: the record's `price` stays empty (`price_raw` is empty and `price_source` is empty in 1,334 of the 1,334 records without a price).
2. For every record without a price, the script reads the saved page again, takes the main product node of its JSON-LD (the same node the record builder uses) and reads the `price` of its `offers`.
3. The row "records with a price although the JSON-LD offer says 0" counts pages that say 0 in the structured data but got a price from the visible page; it is not part of the 1,334.

Result: all 1,334 records without a price carry an offer price of 0 in their structured data, so the paper's 1,334 is the count of pages with no price and a 0 in the structured data. A further 8 pages also say 0 in their structured data but have a price from the visible page; counting those, 1,342 of 6,595 pages say 0. The paper's wording ("give a price of 0 in their structured data") is exact for the 1,334 only if read as "and so have no price in the record".
