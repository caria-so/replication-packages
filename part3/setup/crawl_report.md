# Scale-up crawl, snapshot s2: final report

Eight shops, whole bathroom catalogue, no product cap. One request per second per domain, robots.txt respected, one process per domain, raw HTML and meta stored in `harness/raw/<shop>_s2/`. No agent run and no model call was made. The pilot folders (`harness/raw|crawl|records|index/<shop>`) are untouched. Numbers come from `results/scaleup_s2/manifest.csv` (regenerated after the last rebuild).

Shops: IKEA, Deghi, InBagno, OBI, Iperceramica, Dwelli, Jo-Bagno, Bagnodistile.

## 1. Per shop

| Shop | Engine | Sitemap URLs (in scope) | Filter mode | Kept / fetched | Product pages | Verified (rule v4) | Records | index_version |
|---|---|---|---|---|---|---|---|---|
| IKEA | http | 38,191 | filtered | 5,226 / 5,226 | 5,226 | 897 | 897 | `09241727c06f7a67` |
| Deghi | chrome-render | 39,598 | filtered | 25,476 / 25,476 | 25,197 | 21,683 | 21,683 | `0f82ab5c87ff64fa` |
| InBagno | http | 7,626 | full | 7,320 / 7,320 | 7,295 | 7,295 | 7,295 | `69176a7a12434b5d` |
| OBI | http | 110,825 | filtered | 22,750 / 22,750 | 21,604 | 10,396 | 10,396 | `5e20efac8ef25844` |
| Iperceramica | http | 16,222 | full | 16,222 / 16,222 | 11,591 | 7,619 | 7,619 | `3bc30951590f3040` |
| Dwelli | http | 13,726 | filtered | 12,226 / 12,226 | 12,222 | 6,595 | 6,595 | `a7f403ce2d1ae0e9` (new) |
| Jo-Bagno | http | 4,340 | filtered | 3,769 / 3,769 | 3,636 | 2,407 | 2,407 | `83fb630881560e37` |
| Bagnodistile | http | 1,392 | filtered by the word list, then the recall check (see 3) | 1,392 / 1,392 | 1,082 | 642 | 642 | `975e1106bfeb832c` (new, 8 Dec) |

Notes on the table:
- "Sitemap URLs" are the in-scope product URLs of the shop's own sitemaps (Italian files, own host and locale). "Full" means every sitemap URL was fetched, not only the ones the word list kept.
- Bagnodistile: 30 pages answered HTTP 404 with a full product page as body. Until 8 Dec they counted as verified (672) although the record builder, which only reads live pages, never made records of them; an earlier version of this report wrongly called them duplicates merged by the builder. Rule v4.1 (section 4) ends that: a 4xx/5xx page never verifies, so verified pages and records are both 642. No other shop had such a page.
- All 8 shops were read by plain HTTP except Deghi (see 2).

### Recall check and filter mode

Recall check: 200 random URLs the word list rejected, fetched and verified by breadcrumb. The miss rate is the share that turned out to be bathroom products. Figures are under rule v3/v4 (identical for these samples except Bagnodistile, see 5).

| Shop | Measured miss rate | Mode | Final miss rate |
|---|---|---|---|
| IKEA | 0.5 % | filtered | 0.5 % (est. 129 products missed) |
| Deghi | 4.5 % | filtered | 4.5 % (est. 635) |
| InBagno | 99 % of a pool of 106 rejected URLs | full | **0** (every rejected URL was fetched) |
| OBI | 3.0 % | filtered | 3.0 % (est. 2,321) |
| Iperceramica | 16.7 % | full (above 10 %) | **0** |
| Dwelli | 3.5 % | filtered | 3.5 % (est. 47) |
| Jo-Bagno | 6.0 % | filtered | **6.0 %: a limitation** (est. 18 missed) |
| Bagnodistile | 2.6 % under v4 (12.0 % under v3, which triggered full mode) | full | **0** |

Generic rule, in `harness/scaleup.yaml`: a shop whose miss rate is above 10 % skips the word filter and every sitemap URL is fetched and verified by breadcrumb. The word list is v2 for all shops and was not extended.

### Crawl windows (UTC) and snapshot dates

| Shop | First fetch | Last fetch | Hours |
|---|---|---|---|
| IKEA | 2 Dec 14:43 | 3 Dec 20:04 | 29.4 |
| InBagno | 2 Dec 14:42 | 3 Dec 20:04 | 29.4 |
| OBI | 2 Dec 14:43 | 3 Dec 20:05 | 29.4 |
| Dwelli | 2 Dec 14:43 | 3 Dec 20:05 | 29.4 |
| Jo-Bagno | 2 Dec 14:42 | 3 Dec 20:04 | 29.4 |
| Iperceramica | 2 Dec 14:42 | 4 Dec 17:44 | 51.0 |
| Bagnodistile | 3 Dec 20:04 | 4 Dec 15:17 | 19.2 |
| Deghi | 3 Dec 20:07 | 5 Dec 16:09 | 44.0 |

The whole snapshot lies between 2 and 5 December 2026. Deghi's crawl was interrupted once when the laptop ran out of battery and resumed; the other windows are continuous apart from the cool-downs the rate-limit rules require.

### Record field coverage (share of the shop's records)

| Shop | Price | Availability | Brand | Spec pairs | Description | Breadcrumb | At least 2 variants |
|---|---|---|---|---|---|---|---|
| IKEA | 100 % | 100 % | 100 % | 100 % | 100 % | 100 % | 52.9 % |
| Deghi | 100 % | 100 % | 0 % | 100 % | 100 % | 100 % | 0 % |
| InBagno | 100 % | 100 % | 100 % | 99.95 % | 100 % | 100 % | 0 % |
| OBI | 100 % | 100 % | 9.4 % | 60.2 % | 100 % | 100 % | 0 % |
| Iperceramica | 100 % | 100 % | 0 % | 88.8 % | 100 % | 100 % | 0 % |
| Dwelli | 79.8 % | 100 % | 99.6 % | 99.9 % | 100 % | 100 % | **27.3 %** (was 4.5 %) |
| Jo-Bagno | 100 % | 100 % | 99.4 % | 99.6 % | 100 % | 100 % | 0 % |
| Bagnodistile | 100 % | 94.7 % | 100 % | 57.6 % | 100 % | 100 % | 0.5 % |

## 2. Engine per shop, and Deghi

IKEA, InBagno, OBI, Iperceramica, Dwelli, Jo-Bagno and Bagnodistile were read by plain HTTP. **Deghi publishes breadcrumb and specs only after JavaScript runs; a plain-HTTP reader sees none of it.** Deghi product pages were therefore rendered in Chrome (engine tag `chrome-render` in every stored meta file): one request per second, no stealth settings, and the first challenge page would have stopped the crawl and been reported. No challenge was met (`stopped_by_challenge` is empty, nothing left unfetched). Chrome was used for Deghi product pages only: the sitemap was read over plain HTTP, and the recall check pages were fetched through Chrome too (the first recall sample, taken over plain HTTP, is void and kept as evidence in `harness/raw/deghi_s2_plainhttp_recall_v1`). Deghi's brand is 0 % because the page publishes none; the pilot records had the same gap.

## 3. Shops left out, and why

- **Arcshop: dropped, replaced by Bagnodistile.** Cloudflare returned HTTP 429 on about 90 % of requests even at 20 to 30 seconds spacing and after 5 quiet minutes (probe in `harness/crawl/s2_logs/arcshop_rate_probe.log`). Same rule as Tecnomat: no browser to get past a wall. Owner decision 3 Dec.
- **Tecnomat and Bagnity: out.** No browser runs to get past walls.
- **ShopBagno: out.** Its HTTP 429 is a rate limit, not a wall; it was left out by the owner's selection, not because it blocks reading.

## 4. Verification rules

A page is a "verified bathroom product" when its breadcrumb (JSON-LD BreadcrumbList, else the visible one) passes the rule in `harness/verification_rule.yaml` (`harness/verify_rule.py`). **The pilot used the old rule** (any one of bagno, doccia, sanitari, lavabo, rubinetteria, arredo bagno); the pilot folders keep it and are untouched.

- **v3 (owner, 4 Dec):** a breadcrumb with a kitchen term (cucina, lavello, kitchen, küche) verifies only if it also has a bathroom term (bagno, doccia, sanitari, lavabo, wc, vasca, bathroom). "Rubinetteria" counts only with a bathroom term, or when no kitchen term is present.
  Effect on verified pages per shop, old rule to v3: IKEA 897 to 897; Deghi 21,684 to 21,683 (-1); InBagno 7,295 to 7,295; OBI 10,396 to 10,396; Iperceramica 7,581 to 7,619 (+38); Dwelli 5,600 to 6,595 (-7 kitchen taps, +1,002 from the added terms); Jo-Bagno 1,539 to 2,407 (+868); Bagnodistile 706 to 706. The +1,002 Dwelli and +868 Jo-Bagno additions passed the owner's 20-record check and stay.
- **v4 (owner, 5 Dec, generic):** a bathroom term found only in a title-level breadcrumb entry (the entry equal to the product title) does not verify the record when another, non-title level names a non-bathroom department (`department_terms`: giardino, cucina, esterno, garden, kitchen). A bathroom term at a non-title level still verifies, and breadcrumbs with no department level (including title-only breadcrumbs) behave as in v3. Example: `Home > Giardino > Doccia Luna In Alluminio Grigia` is a garden shower and no longer verifies. Future fetches use v4 (`judge_page` in `harness/scaleup.py`).
  Offline re-verification of all stored pages (no fetch), removals per shop: **IKEA 0, Deghi 0, InBagno 0, OBI 0, Iperceramica 0, Dwelli 0, Jo-Bagno 0, Bagnodistile 34** (all 34 under `Giardino`: garden showers, shower platforms, shower covers and a spare part).   Items with "esterno" in the title ("miscelatore doccia esterno") stay: the word is a title-level term there, with no department above it.
- **v4.1 (owner, 8 Dec, generic): a record needs a live page.** A page that answered HTTP 4xx/5xx is never verified, whatever its body shows (`live_page_max_status` in the rule file; applied offline in `_reverify_log` and at fetch time in `harness/scaleup.py`). Removals: **Bagnodistile 30** (all HTTP 404; one of them is the shower mixer "Miscelatore doccia esterno" without a stored title that v4 had left verified); every other shop 0 (no verified page with a status of 400 or more). Bagnodistile: 672 to 642 verified pages, 642 records (unchanged: they were never in the records), index `ad4956121f3c2c96` to `975e1106bfeb832c` (the version binds the rule hash).
  Only Bagnodistile changed, so only Bagnodistile was rebuilt for v4 and v4.1. The other seven shops have identical records under v4 and keep their index versions (checked by recomputing the version, not assumed).

## 5. Variants, price on request, Magento

- **Why Deghi and InBagno showed 0 % variants:** the pilot records had 0 % too. The pilot's variant task used title families (`harness/families.py`), not the `variants` field. The shops publish sizes and finishes as separate products (no variant markup on Deghi, OBI and Iperceramica; only theme-setting words on InBagno and Jo-Bagno). Families need a subcategory, which sitemap discovery does not give; they now take it from the breadcrumb (`crumb_group`), with no change to pilot behaviour.
- **Family share** (records in a family) after the final rebuilds: IKEA 4.7 %, Deghi 2.9 %, InBagno 4.3 %, OBI 0.3 %, Iperceramica 1.5 %, Dwelli 51.8 %, Jo-Bagno 8.1 %, Bagnodistile 42.8 % (was 40.4 % before v4 removed the garden items). Dwelli (3 subcategories, title-only breadcrumbs) and Bagnodistile (few model lines) are high because the subcategory cannot split them. No variant intents are generated for the scored run, so the owner's families hand check was skipped.
- **Dwelli configurator (approved 5 Dec).** `harness/records.py` now reads Magento configurable products generically (`magento_variants`): `jsonConfig` or `spConfig` in `<script type="text/x-magento-init">`, one option per sellable combination from `index`, label "Attribute: Option / Attribute: Option" (just the option when there is one attribute), price from `optionPrices.finalPrice`; a price of 0 is stored as no price. The record's own entry is labelled "base product (no option selected)". Nothing in it is Dwelli-specific, and non-Magento pages return nothing (control: 40 IKEA records produced identical variants before and after).
  Result, Dwelli rebuilt only: **1,523 records now carry options read from the configurator** (median 10 options, up to 101; 13,455 of 13,586 option rows have a price, the other 131 belong to the 46 price-on-request records and carry no price). Records with at least 2 variants went from **294 (4.5 %) to 1,799 (27.3 %)**: a gain of 1,505; the other 18 of the 1,523 already had options from page markup, now replaced by the configurator's. In all 1,477 records that have a page price, the base entry's price equals the page price; option prices differ among themselves in 1,446 of them. index_version `68b88e862a62e94d` to `a7f403ce2d1ae0e9`.
  An earlier 94-of-400 sample estimated about 23 % of pages; the full rebuild gives 1,523 of 6,595 records (23.1 %).
- **Magento check on the other 7 shops:** none is Magento. A text search over all stored pages found `x-magento-init` on 0 pages of IKEA (5,605), Deghi (25,676), InBagno (7,306), OBI (23,128), Iperceramica (16,221), Jo-Bagno (4,003) and Bagnodistile (1,321), and 12,531 of 12,531 on Dwelli. A dry run of the reader on a 400-page sample from each of the 7 shops, and on all Bagnodistile pages, returned no options. Platform hints in the raw pages: InBagno and Bagnodistile are PrestaShop, Jo-Bagno is WooCommerce. So no other shop would gain and no other shop was rebuilt.
- **Dwelli: 1,334 records are price on request** (JSON-LD price 0, a quote form instead of a price; Dwelli's price coverage is 79.8 % because of them). Not an extraction miss.
- **Dwelli's schema availability is not a stock statement** (1,334 price-on-request records are tagged 749 OutOfStock and 585 InStock by the same schema field), so it must not be used in live checks.

## 6. Hand check (general, 20 random verified records per shop, 160 rows)

`results/scaleup_s2/hand_check_general_20261205_214648.csv` holds my reading; the owner confirmed it, and the sheet with the confirmation is `results/scaleup_s2/hand_check_general_confirmed_20261205.csv`. Resolution rules from the owner: OBI's plumbing items count as bathroom (OBI files them under "Bagno"), and InBagno's laundry set counts. **All 8 shops pass.**
- 159 of 160 rows are bathroom products; the 5 rows I had marked n or unsure resolve as: OBI pipe fitting, OBI washing-machine tap, OBI gas water heater and InBagno laundry set: yes (owner rule); the Bagnodistile garden shower: no, and rule v4 removes it from the verified set.
- Record and page agreement: all 160 rows are single products and the record matches the page (3 rows have no price because they are price on request; 10 IKEA rows were compared with the JSON-LD Offer price, all equal).

## 7. Caveats

- **Jo-Bagno:** recall miss 6.0 % (est. 18 products missed of its rejected URLs); it kept the word filter and this is a limitation of its coverage.
- **OBI** (3.0 %, est. 2,321 products) and **Deghi** (4.5 %, est. 635) also kept the word filter, below the 5 % threshold.
- **Iperceramica:** 1 URL ends in `TooManyRedirects` and is not fetched.
- **InBagno:** 14 URLs answered HTTP 403 as single pages and are not fetched; the crawl continued (not a block of the shop).
- **Dwelli and Jo-Bagno** breadcrumbs hold only the title ("Home > Title"): the verification rests on the title terms there, and families cannot use a subcategory.
- **Brand coverage:** Deghi 0 %, Iperceramica 0 %, OBI 9.4 %; spec pairs: OBI 60 %, Bagnodistile 58 %, Iperceramica 89 %.
- Bagnodistile is small (642 records) and has a 12.0 % v3 recall miss that made its full fetch necessary; under v4 the same sample gives 2.6 %.
- Bagnodistile: the 30 pages that answered HTTP 404 are not verified and have no record (rule v4.1).

## 8. Fixes made during the crawl

- An empty 404 body was counted as a block and caused false cool-downs on Bagnodistile (71 dead sitemap URLs); the leftovers were fetched after the fix.
- `harness/records.py` never deleted record files of products that stopped verifying (Dwelli kept 7 kitchen taps until a clean rebuild). A full rebuild now removes stale files.
- Chrome would have reused plain-HTTP recall pages for Deghi; those pages were moved aside before the Chrome run.
- A stale cool-down process would have resumed Deghi under the old rule after the battery loss; it was stopped before the deliberate resume.
- `index_version` now includes the hash of the verification rule for a crawl folder that carries a rule record (v3, or v4 where v4 changed the verified set). Index versions before the v3 rebuild are in `harness/crawl/s2_logs/index_versions_before_v3.json`; Dwelli's count before the configurator is in `harness/crawl/s2_logs/dwelli_variants_before_magento.json`.

## 9. Files

- `results/scaleup_s2/manifest.csv`: per-shop numbers above.
- `harness/crawl/<shop>_s2/`: sitemap, filter lists, recall logs, `pages.jsonl` (the last row of a URL wins), `snapshot.json`, `reverify_v3.json`, `reverify_v4.json`. Logs before each re-verification are kept as `pages_rule_v2.jsonl` and `recall_<ver>_rule_v2.jsonl`.
- `harness/records/<shop>_s2`, `harness/index/<shop>_s2`: records and indexes.
- `harness/verification_rule.yaml`, `harness/verify_rule.py`, `harness/bathroom_vocabulary.yaml` (v2), `harness/scaleup.yaml`.
- Tests: `tests/test_scaleup.py` (rule v3 and v4, Magento reader, filter mode, 404 handling).
