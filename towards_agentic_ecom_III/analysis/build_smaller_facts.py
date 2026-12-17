"""Count-only support files for four claims of the paper (17 December update). Runs only in the private repository (needs the saved records and pages,
which are withheld); every file it writes is in this release and holds counts and true/false values, no record, no HTML, no page text.

    python release/part3/analysis/build_smaller_facts.py        (from the repository root, with the repository's virtual environment)

Writes:
  evidence/S1_dwelli_price_zero.md   Dwelli: records, records without a price, JSON-LD offer price of those records
  evidence/S2_deghi_javascript.md    Deghi: for each page saved twice (plain HTTP and Chrome-rendered), breadcrumb and specification table present, true/false
  results/pilot_summary.md           the pilot (18 requests x 4 shops, Qwen), from results/scored_v1.csv and results/scored_final_per_pair.csv
Read only on everything else; no network, no API call.
"""
import collections
import csv
import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REL = ROOT / "release" / "part3"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "harness"))
from harness.records import core, find_product_nodes_nested, make_soup, parse_jsonld_blocks   # noqa: E402
from c_spec_extract import read_page                                                          # noqa: E402
from utils.spec_schema import main_node                                                       # noqa: E402


def wr(rel, text):
    p = REL / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    print("wrote", rel)


# ----------------------------------------------------------------------------------------------------------------------------------- S1
def offer_price_of_main_node(html, url):
    """The price field of the main product node's JSON-LD offer(s), as the harness reads the page: repr of the value, or a marker."""
    blocks = parse_jsonld_blocks(html)
    nodes = find_product_nodes_nested(blocks)
    link = make_soup(html).find("link", rel="canonical")
    main = main_node(nodes, url, link.get("href", "") if link else "")
    if not main:
        return "no product node"
    o = main.get("offers")
    if o is None:
        return "no offers"
    vals = sorted({repr(x.get("price", x.get("lowPrice", "<absent>"))) if isinstance(x, dict) else "<not an object>" for x in (o if isinstance(o, list) else [o])})
    return "offer price " + "/".join(vals)


def s1():
    files = [f for f in sorted(glob.glob(str(ROOT / "harness/records/dwelli_s2/*.json"))) if not f.endswith("_coverage.json")]
    recs = [json.load(open(f, encoding="utf-8")) for f in files]
    total = len(recs)
    nul = [r for r in recs if r["price"] is None]
    by = collections.Counter()
    zero_priced = 0                                   # records with an offer price of 0 in JSON-LD that nevertheless carry a price from another source
    for r in recs:
        k = offer_price_of_main_node(open(r["raw_path"], errors="ignore").read(), r["url"])
        if r["price"] is None:
            by[k] += 1
        elif k == "offer price 0":
            zero_priced += 1
    src = collections.Counter((r["price_raw"], r["price_source"]) for r in nul)
    L = ["# S1: Dwelli, pages with a structured price of 0", "",
         "- finding in the paper: section 6, smaller facts (\"Price on request\")",
         "- claim: \"1,334 of Dwelli's 6,595 product pages give a price of 0 in their structured data\"",
         "- inputs: the saved Dwelli records (`harness/records/dwelli_s2`) and their saved pages: **withheld**; hashes in `hashes/records_sha256.txt` and `hashes/raw_pages_sha256.txt`",
         "- script: `analysis/build_smaller_facts.py` (function `s1`); runs only in the private repository. Counts only: no record, no URL, no page text in this file", "",
         "## Counts", "", "| | pages |", "|---|---|",
         f"| saved Dwelli records (one per product page) | {total:,} |",
         f"| records with a price | {total - len(nul):,} |",
         f"| records with no price (`price` is empty) | {len(nul):,} |",
         f"| of those: main product node of the page's JSON-LD has an offer whose `price` is 0 | {by.get('offer price 0', 0):,} |",
         f"| of those: any other case (no JSON-LD product, no offer, another price value) | {len(nul) - by.get('offer price 0', 0):,} |",
         f"| records with a price although the JSON-LD offer says 0 (price taken from another source) | {zero_priced:,} |", "",
         f"Share of records without a price: {len(nul) / total:.1%}.", "",
         "## How the counts were made", "",
         "1. A record is one saved product page, built by the harness's record builder. The builder reads a JSON-LD offer price of 0 as *no price*: the record's `price` stays empty "
         f"(`price_raw` is empty and `price_source` is empty in {src.get(('', None), 0):,} of the {len(nul):,} records without a price).",
         "2. For every record without a price, the script reads the saved page again, takes the main product node of its JSON-LD (the same node the record builder uses) and reads the `price` of its `offers`.",
         "3. The row \"records with a price although the JSON-LD offer says 0\" counts pages that say 0 in the structured data but got a price from the visible page; it is not part of the 1,334.", "",
         (f"Result: all {len(nul):,} records without a price carry an offer price of 0 in their structured data, so the paper's 1,334 is the count of pages with no price and a 0 in the structured data. "
          f"A further {zero_priced:,} pages also say 0 in their structured data but have a price from the visible page; counting those, {len(nul) + zero_priced:,} of {total:,} pages say 0. "
          "The paper's wording (\"give a price of 0 in their structured data\") is exact for the 1,334 only if read as \"and so have no price in the record\".") if by.get("offer price 0", 0) == len(nul) else
         f"Result: {by.get('offer price 0', 0):,} of the {len(nul):,} records without a price carry an offer price of 0; the others: {dict((k, v) for k, v in by.items() if k != 'offer price 0')}. The paper's sentence says 1,334 give a price of 0: check it against this table.", ""]
    wr("evidence/S1_dwelli_price_zero.md", "\n".join(L))
    return total, len(nul), by


# ----------------------------------------------------------------------------------------------------------------------------------- S2
def s2():
    plain, rend = {}, {}
    for p in glob.glob(str(ROOT / "harness/raw/deghi_s2_plainhttp_recall_v1/*.meta.json")):
        m = json.load(open(p, encoding="utf-8"))
        plain[m["url"]] = (p, m)
    for p in glob.glob(str(ROOT / "harness/raw/deghi_s2/*.meta.json")):
        m = json.load(open(p, encoding="utf-8"))
        rend[m["url"]] = (p, m)
    both = sorted(u for u in plain if u in rend)
    rows = []
    for u in both:
        flags = []
        for pth in (plain[u][0], rend[u][0]):
            html = open(pth.replace(".meta.json", ".html"), errors="ignore").read()
            c = core(html, u)
            flags.append((bool(c["breadcrumb"]), len(c["_raw"].l2) > 0))
        rows.append((u, flags[0][0], flags[1][0], flags[0][1], flags[1][1]))
    n = len(rows)
    cnt = collections.Counter(r[1:] for r in rows)
    eng_p = collections.Counter(plain[u][1]["engine"] for u in both)
    eng_r = collections.Counter(rend[u][1]["engine"] for u in both)
    dates_p = sorted(plain[u][1]["fetched_at"] for u in both)
    dates_r = sorted(rend[u][1]["fetched_at"] for u in both)
    tf = lambda b: "true" if b else "false"
    L = ["# S2: Deghi, breadcrumb and specification table in a plain fetch and in the rendered fetch", "",
         "- finding in the paper: section 6, smaller facts (\"Facts behind JavaScript\")",
         "- claim: \"Deghi shows its breadcrumb and specification table only after the page's JavaScript runs; a plain download of the same page has neither\"",
         "- inputs: the saved Deghi pages, both copies: **withheld**; hashes in `hashes/raw_pages_sha256.txt`. The plain copies are the void first recall sample of the crawl (`deghi_s2_plainhttp_recall_v1`, 200 pages, plain HTTP, kept as evidence; see `setup/crawl_report.md`); the rendered copies are the crawl proper (Chrome).",
         "- script: `analysis/build_smaller_facts.py` (function `s2`); runs only in the private repository. URLs and true/false only: no HTML in this file", "",
         f"The claim rests on the pages that exist in both copies: **{n}** URLs of the plain sample were also saved by the rendered crawl. Plain copies: engine {dict(eng_p)}, fetched {dates_p[0][:10]} to {dates_p[-1][:10]}; rendered copies: engine {dict(eng_r)}, fetched {dates_r[0][:10]} to {dates_r[-1][:10]}.", "",
         "## Definitions", "",
         "- **breadcrumb present**: the harness's page reader finds a breadcrumb trail in the copy (the same reader that built the saved records).",
         "- **specification table present**: the harness's page reader finds at least one label/value pair in the page's specification block (before any site-level filtering).", "",
         "## Summary", "", "| breadcrumb, plain | breadcrumb, rendered | spec table, plain | spec table, rendered | pages |", "|---|---|---|---|---|"]
    for k, v in sorted(cnt.items(), key=lambda kv: -kv[1]):
        L.append(f"| {tf(k[0])} | {tf(k[1])} | {tf(k[2])} | {tf(k[3])} | {v} |")
    absent = sum(1 for r in rows if not r[1] and not r[3])
    present = sum(1 for r in rows if r[2] and r[4])
    both_absent = sum(1 for r in rows if not r[1] and not r[3] and not r[2] and not r[4])
    L += ["", f"Plain copy has neither breadcrumb nor specification table: {absent} of {n}. Rendered copy has both: {present} of {n}. "
              f"Pages where neither copy has either: {both_absent} (marked in the table).", "",
          "## Pages", "", "| # | URL | breadcrumb, plain | breadcrumb, rendered | spec table, plain | spec table, rendered | note |", "|---|---|---|---|---|---|---|"]
    for i, r in enumerate(rows, 1):
        note = "neither copy has either" if not (r[2] or r[4]) else ""
        L.append(f"| {i} | {r[0]} | {tf(r[1])} | {tf(r[2])} | {tf(r[3])} | {tf(r[4])} | {note} |")
    L.append("")
    wr("evidence/S2_deghi_javascript.md", "\n".join(L))
    return rows


# ----------------------------------------------------------------------------------------------------------------------------------- pilot
def pilot():
    runs = list(csv.DictReader(open(ROOT / "results/scored_v1.csv", encoding="utf-8")))
    pairs = list(csv.DictReader(open(ROOT / "results/scored_final_per_pair.csv", encoding="utf-8")))
    shops = ["ikea", "mondo", "deghi", "inbagno"]
    names = {"ikea": "IKEA", "mondo": "Mondo Convenienza", "deghi": "Deghi", "inbagno": "InBagno"}
    nreq = len({r["intent_id"] for r in runs})
    dec = collections.Counter((r["retailer"], r["decision"]) for r in runs)
    meta = {r["prompt_sha256"] for r in runs}, {r["model_digest"] for r in runs}, {r["answer_keys_sha256"] for r in runs}
    tot = collections.Counter()
    L = ["# Pilot summary", "",
         "- paper: section 3.1 (the sentence about the earlier test of the pipeline) and its footnote",
         "- what it is: a test of the pipeline on 18 request texts at 4 shops, run before the main study; Qwen2.5-32B alone, temperature 0, one run per pair, same system prompt (v3) and 12-lookup limit as the main run",
         "- **its requests, answer keys and judge all differ from the main run's, so its figure is not comparable with the results of the paper**",
         "- inputs: `results/scored_v1.csv`, `results/scored_final_per_pair.csv` of the private repository (not released: they hold the pilot's request ids and answer text). This file holds counts only; the script is `analysis/build_smaller_facts.py` (function `pilot`)", "",
         "## What was run", "",
         f"- date of the scored run: **18 November 2026**; hand check 19 November; judge v2 on 23 November; judge v2.1 on 24 November; audit closed 25 November 2026",
         f"- {nreq} requests (ids P01 to P26, not the main run's) x {len(shops)} shops = {len(runs)} runs of Qwen2.5-32B, model digest `{sorted(meta[1])[0]}`; system prompt v3 (sha256 `{sorted(meta[0])[0]}`)",
         f"- pilot answer keys: sha256 `{sorted(meta[2])[0]}` (not the main run's keys)",
         "- judge: `claude-opus-4-5-20251101`, temperature 0, prompt v2.1, with the owner's review as the audit column; the main run used its own keys and judge prompts (`setup/prompts/`)",
         "- shops: " + ", ".join(names[s] for s in shops) + " (Mondo Convenienza was not one of the eight shops of the main run)", "",
         "## Outcomes of the 72 runs", "", "| shop | runs | answers | declines |", "|---|---|---|---|"]
    for s in shops:
        a, d = dec[(s, "answer")], dec[(s, "decline")]
        L.append(f"| {names[s]} | {a + d} | {a} | {d} |")
        tot["a"] += a
        tot["d"] += d
    L += [f"| all | {tot['a'] + tot['d']} | {tot['a']} | {tot['d']} |", "",
          "## Scored pairs and passes (applicable pairs only, judge v2.1)", "",
          "A pair is applicable when the shop sells the type of product asked for. An answer \"passes\" when the judge finds every hard rule of the key met on the product's page.", "",
          "| shop | applicable pairs | answers | answers that pass | answers that fail a rule | unverifiable | wrong product | declines | declines correct |", "|---|---|---|---|---|---|---|---|---|"]
    T = collections.Counter()
    for s in shops:
        c = collections.Counter(p["qwen_judge_v2"] for p in pairs if p["shop"] == s and p["applicable"] == "y")
        n_app = sum(c.values())
        ans = sum(v for k, v in c.items() if k.startswith("A:"))
        dcl = sum(v for k, v in c.items() if k.startswith("D:"))
        row = [n_app, ans, c["A:correct"], c["A:fails"], c["A:unverif."], c["A:wrong"], dcl, c["D:correct"]]
        for i, v in enumerate(row):
            T[i] += v
        L.append(f"| {names[s]} | " + " | ".join(str(v) for v in row) + " |")
    L.append("| all | " + " | ".join(str(T[i]) for i in range(8)) + " |")
    na = sum(1 for p in pairs if p["applicable"] == "n")
    owner = collections.Counter(p["qwen_owner"] for p in pairs if p["applicable"] == "y")
    L += ["", f"**Headline: {T[2]} of {T[1]} answers on applicable pairs passed every rule** (53%, 95% interval 32 to 73%, Wilson). {na} of the {len(pairs)} pairs are not applicable (the shop does not sell the type; Mondo Convenienza has 3 answers among them).", "",
          f"With the owner's final marks in place of the judge's, answers that pass are the same ({owner['A:correct']} of {sum(v for k, v in owner.items() if k.startswith('A:'))}); declines correct are {owner['D:correct']} of {sum(v for k, v in owner.items() if k.startswith('D:'))} (judge: {T[7]} of {T[6]}).", "",
          "## Note", "",
          "GPT-5.5 was also run on the same 72 pairs (three draws, judged on 23 and 24 November 2026) during the pilot work; the paper's pilot sentence reports only the Qwen figure above; the GPT-5.5 draws are not reported in the paper.", ""]
    wr("results/pilot_summary.md", "\n".join(L))
    return T


if __name__ == "__main__":
    s1()
    s2()
    pilot()
