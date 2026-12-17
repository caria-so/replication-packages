"""Check 2 (no API calls): recount the judge quotes flagged "not found verbatim" (`quote_ok = n`) after a wider normalisation.

Output: results/scored_v2/post_freeze_checks/quote_recount/ (quote_events.csv, quote_recount.md). Frozen files are read only.

What the flag is. At judge time (harness/judge.py `quote_ok`) a quote counts as verbatim when `norm(quote) in norm(evidence)` with norm = casefold + whitespace runs collapsed. The evidence is the page text the
judge was given (`judge.page_text`: title, breadcrumb, price, availability, structured data, spec lines, variants, description cut at 6000 characters; for a decline the candidate pages cut at 2500) plus every tool
result it received (search / get_product on the shop's index, JSON). The tool-result part is not stored, and the queries are cut at 90 characters, so the exact judge-time evidence cannot be rebuilt. The recount
therefore tests each quote against a SUPERSET of what the judge could have seen, built from the saved records:
  A  the cited page (answer url / candidate url): `judge.page_text` (full description) and the get_product JSON of the record;
  B  the same for every other record of the shop (a quote that sits on another page of the shop).
Two normalisations:
  old  = harness.judge.norm (casefold, whitespace)                       [reproduces the flag if the evidence were the same]
  new  = old + curly quotes -> straight quotes (single and double, also low and angle ones), non-breaking space and every Unicode space/line break -> one space   [the owner's list: quotes, whitespace and line breaks, case]
Extra tier, shown for information only and NOT counted in "after": dashes -> '-', JSON backslash escapes removed, ellipsis '...' / the Unicode ellipsis splitting the quote into segments that must each be found, spacing around ':' and '|' ignored.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from harness import judge                                          # noqa: E402
from harness.decline_filter import load_records                   # noqa: E402
from harness.records import norm_url                              # noqa: E402
from harness.tools import Tools                                    # noqa: E402
from harness.index import Index                                    # noqa: E402

OUT = ROOT / "results" / "scored_v2"
DEST = OUT / "post_freeze_checks" / "quote_recount"
DEST.mkdir(parents=True, exist_ok=True)

QUOTES = {"\u2018": "'", "\u2019": "'", "\u201a": "'", "\u201b": "'", "\u2032": "'", "\u00b4": "'", "`": "'",
          "\u201c": '"', "\u201d": '"', "\u201e": '"', "\u201f": '"', "\u2033": '"', "\u00ab": '"', "\u00bb": '"'}


def n_old(s: str) -> str:
    return judge.norm(s)


def n_new(s: str) -> str:
    s = "".join(QUOTES.get(c, c) for c in (s or ""))
    s = re.sub(r"[\s\u00a0\u2000-\u200a\u2028\u2029\u202f\u205f\u3000]+", " ", s)       # \s already matches most; spelled out for clarity
    return s.casefold().strip()


def n_extra(s: str) -> str:
    s = n_new(s)
    s = re.sub(r"[\u2010-\u2015\u2212]", "-", s)
    s = s.replace('\\"', '"').replace("\\'", "'").replace("\\/", "/").replace("\\\\", "\\")
    s = re.sub(r"\s*([:|])\s*", r"\1", s)
    return s


def segments(q: str) -> list:
    return [x.strip() for x in re.split(r"\.\.\.|\u2026", q) if x.strip()]


def ret_of(r: str) -> str:
    return r if r.endswith("_s2") else r + "_s2"


# ------------------------------------------------------------------ evidence
RECS, BY_URL, EVID, TOOLS = {}, {}, {}, {}


def load(ret: str) -> None:
    if ret in RECS:
        return
    recs = load_records(ret)
    RECS[ret] = recs
    BY_URL[ret] = {norm_url(r["url"]): r for r in recs}
    TOOLS[ret] = Tools(Index(ret))


def evidence_of(ret: str, rec: dict) -> dict:
    k = (ret, rec["id"])
    if k not in EVID:
        pt = judge.page_text(rec, 100000)
        try:
            gp = json.dumps(TOOLS[ret].get_product(rec["id"]), ensure_ascii=False)
        except Exception:                                       # noqa: BLE001
            gp = ""
        EVID[k] = pt + "\n" + gp
    return EVID[k]


def test(ret: str, url: str, quote: str) -> dict:
    """Where is the quote? -> {old_cited, new_cited, old_shop, new_shop, extra_cited, extra_shop}."""
    load(ret)
    cited = BY_URL[ret].get(norm_url(url)) if url else None
    res = {"cited_page_found_in_records": bool(cited)}
    ev = evidence_of(ret, cited) if cited else ""
    qo, qn, qx = n_old(quote), n_new(quote), n_extra(quote)
    res["old_cited"] = bool(qo) and qo in n_old(ev)
    res["new_cited"] = bool(qn) and qn in n_new(ev)
    nq = lambda x: judge.norm("".join(QUOTES.get(c, c) for c in (x or "")))              # quote mapping only (old norm after it)
    ns = lambda x: judge.norm(re.sub(r"[\u00a0\u2000-\u200a\u202f\u2028\u2029]+", " ", x or ""))   # unicode spaces only
    res["quotes_only_cited"] = bool(qo) and nq(quote) in nq(ev)
    res["spaces_only_cited"] = bool(qo) and ns(quote) in ns(ev)
    nev_x = n_extra(ev) if ev else ""
    res["extra_cited"] = bool(qx) and (qx in nev_x or all(n_extra(s) in nev_x for s in segments(quote)))
    old_shop = new_shop = extra_shop = None
    if not (res["new_cited"]):
        for r in RECS[ret]:
            if cited is not None and r["id"] == cited["id"]:
                continue
            e = evidence_of(ret, r)
            if old_shop is None and qo in n_old(e):
                old_shop = r["url"]
            if new_shop is None and qn in n_new(e):
                new_shop = r["url"]
            if new_shop is not None:
                break
    res["old_shop"], res["new_shop"] = old_shop or "", new_shop or ""
    if not res["new_cited"] and not new_shop and not res["extra_cited"]:
        for r in RECS[ret]:
            e = n_extra(evidence_of(ret, r))
            if n_extra(quote) in e or all(n_extra(s) in e for s in segments(quote)):
                extra_shop = r["url"]
                break
    res["extra_shop"] = extra_shop or ""
    return res


def nearest_lines(ret: str, url: str, quote: str) -> list:
    """Lines of the cited page's text (judge.page_text, full) that start with the quote's first word (case-folded), at most 4 (the description line is cut at 160 characters)."""
    load(ret)
    cited = BY_URL[ret].get(norm_url(url))
    if not cited or not quote.split():
        return []
    w = quote.split()[0].casefold().rstrip(":")
    out = []
    for l in judge.page_text(cited, 100000).splitlines():
        if w in l.casefold() and not l.startswith("DESCRIZIONE:"):
            out.append(l[:200])
    desc = (cited.get("description") or "")
    i = desc.casefold().find(w)
    if i >= 0:
        out.append("description: …" + re.sub(r"\s+", " ", desc[max(0, i - 40): i + 120]) + "…")
    return out[:4]


def seg_status(ret: str, url: str, quote: str) -> list:
    load(ret)
    cited = BY_URL[ret].get(norm_url(url))
    ev = n_new(evidence_of(ret, cited)) if cited else ""
    return [(pc.strip(), n_new(pc) in ev) for pc in re.split(r"\.\.\.|\u2026| \| ", quote) if pc.strip()]


# ------------------------------------------------------------------ the quote events
def rd(p):
    return list(csv.DictReader(p.open(encoding="utf-8", newline="")))


EVENT_FILES = []        # (file, quote col, url cols, retailer col, intent col, constraint col)
for s in ("bagnodistile", "deghi", "dwelli", "ikea", "inbagno", "iperceramica", "jobagno", "obi"):
    EVENT_FILES.append((f"judged_{s}_constraints.csv", "quote", ("answer_url",), "retailer", "intent_id", "constraint"))
    EVENT_FILES.append((f"judged_{s}.csv", "judge_quote", ("judge_candidate_url", "answer_url"), "retailer", "intent_id", None))
EVENT_FILES += [("final_judged.csv", "judge_quote", ("judge_candidate_url", "answer_url"), "retailer", "intent_id", None),
                ("rejudge_rules.csv", "new_quote", ("answer_url",), "retailer", "intent_id", "constraint"),
                ("rejudge_declines_correct.csv", "new_quote", ("new_candidate_url",), "retailer", "intent_id", None),
                ("rejudge_declines_unverifiable.csv", "new_quote", ("new_candidate_url", "old_candidate_url"), "retailer", "intent_id", None),
                ("rejudge_declines_wrong.csv", "new_quote", ("new_candidate_url", "old_candidate_url"), "retailer", "intent_id", None),
                ("spotcheck_decline_correct.csv", "new_quote", ("new_candidate_url",), "retailer", "intent_id", None),
                ("filter_audit.csv", "quote", ("answer_url", "candidate_url"), "retailer", "intent_id", None)]


def main() -> None:
    events, composite = [], []
    for fname, qc, ucs, rc, ic, cc in EVENT_FILES:
        p = OUT / fname
        if not p.exists():
            continue
        for ln, r in enumerate(rd(p), 2):
            if "quote_ok" not in r:
                continue
            q = (r.get(qc) or "").strip()
            url = next((r[c] for c in ucs if r.get(c)), "")
            row = {"file": fname, "line": ln, "retailer": r.get(rc, ""), "intent_id": r.get(ic, ""), "constraint": r.get(cc, "") if cc else "", "url": url, "quote": q, "quote_ok": r["quote_ok"]}
            (events if q else composite).append(row)
    # ---- test every quote (all y and n: the recount also checks that the y rows stay found under the new rule)
    for e in events:
        res = test(ret_of(e["retailer"]), e["url"], e["quote"])
        e.update(res)
        e["new_found"] = "y" if (res["new_cited"] or res["new_shop"]) else "n"
        e["new_found_where"] = "cited page" if res["new_cited"] else ("other page of the shop" if res["new_shop"] else "")
        e["category"] = ("a: found only with the new normalisation" if res["new_cited"] and not res["old_cited"] else
                         "b: on the saved cited page under the old rule too" if res["old_cited"] else
                         "c: only on another page of the shop" if res["new_shop"] else "d: not found")
    flagged = [e for e in events if e["quote_ok"] == "n"]
    fixed = [e for e in flagged if e["new_found"] == "y"]
    still = [e for e in flagged if e["new_found"] == "n"]
    # ---- composite rows (answer rows: the flag is the AND over the rule quotes; the quote column is empty)
    per_rule = defaultdict(list)
    for e in events:
        if e["file"].endswith("_constraints.csv") or e["file"] == "rejudge_rules.csv":
            per_rule[(e["retailer"], e["intent_id"], norm_url(e["url"]))].append(e)
    comp_rows = []
    for c in composite:
        if c["quote_ok"] != "n":
            continue
        rules = per_rule.get((c["retailer"], c["intent_id"], norm_url(c["url"])), [])
        bad = [x for x in rules if x["quote_ok"] == "n"]
        comp_rows.append({**c, "rule_quotes": len(rules), "rule_quotes_flagged_n": len(bad), "rule_quotes_still_not_found": sum(1 for x in bad if x["new_found"] == "n")})
    cols = ["file", "line", "retailer", "intent_id", "constraint", "url", "quote_ok", "category", "new_found", "new_found_where", "old_cited", "new_cited", "old_shop", "new_shop", "extra_cited", "extra_shop", "quote"]
    with (DEST / "quote_events.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(events)
    # ---- report
    by_file = defaultdict(lambda: Counter())
    for e in events:
        by_file[e["file"]]["quotes"] += 1
        if e["quote_ok"] == "n":
            by_file[e["file"]]["flagged"] += 1
            by_file[e["file"]]["a"] += e["category"].startswith("a")
            by_file[e["file"]]["b"] += e["category"].startswith("b")
            by_file[e["file"]]["c"] += e["category"].startswith("c")
            by_file[e["file"]]["still"] += e["new_found"] == "n"
        if e["quote_ok"] == "y" and e["new_found"] == "n":
            by_file[e["file"]]["y_lost"] += 1
    distinct = {}
    for e in flagged:
        distinct.setdefault((e["retailer"], e["url"], e["quote"]), e)
    d_fixed = [e for e in distinct.values() if e["new_found"] == "y"]
    d_still = [e for e in distinct.values() if e["new_found"] == "n"]
    md = ["# Check 2: judge quotes \"not found verbatim\", recounted after normalisation\n",
          "No API calls. Script `analysis/check_quote_recount.py`; per-quote table `quote_events.csv`. Frozen files are read only.\n",
          "## What was counted\n",
          "The flag is `quote_ok = n` in the judge files (`judged_*_constraints.csv`, `judged_*.csv`, `final_judged.csv`, `rejudge_*.csv`, `spotcheck_decline_correct.csv`, `filter_audit.csv`). "
          "The check at judge time (`harness/judge.py`, `quote_ok`) is `norm(quote) in norm(evidence)` with norm = case-fold and whitespace collapsed; the evidence is the page text the judge was shown plus the tool results it received "
          "(`harness/judge2.py`). **Curly quotes were not normalised at judge time.** The tool results are not stored, so the judge-time evidence cannot be rebuilt exactly; each quote is tested against a superset built from the saved records "
          "(the cited page's `page_text` with the full description and its `get_product` JSON, then every other page of the shop). A quote counts as found after normalisation if it occurs on the cited page, or, failing that, on another page of "
          "the same shop (marked, because then the judge quoted a page other than the one it named).\n",
          "New normalisation: curly, low and angle quotes to straight quotes; non-breaking and other Unicode spaces, tabs and line breaks to one space; case-folding. "
          "Extra tier (information only, not counted): dashes, JSON escapes, splitting at `...`, spacing around `:` and `|`.\n",
          "## Counts\n",
          f"Quotes in the files: {len(events)} rows with a non-empty quote (the same quote can sit in several files: a first-pass row, its re-judge, and `final_judged.csv`).\n",
          "| file | quotes | flagged `n` (before) | a: found only with the new normalisation | b: on the saved page under the old rule too | c: only on another page | still not found (after) | `y` rows no longer found |", "|---|---|---|---|---|---|---|---|"]
    for f, c in by_file.items():
        md.append(f"| `{f}` | {c['quotes']} | {c['flagged']} | {c['a']} | {c['b']} | {c['c']} | {c['still']} | {c['y_lost']} |")
    tot = lambda k: sum(c[k] for c in by_file.values())
    md.append(f"| **all** | {len(events)} | **{len(flagged)}** | **{tot('a')}** | **{tot('b')}** | **{tot('c')}** | **{len(still)}** | {tot('y_lost')} |")
    md += ["", f"**Before: {len(flagged)} flagged quote rows. After: {len(still)} still not found, {len(fixed)} found on the saved pages.** Of the {len(fixed)}: {tot('a')} are found only because of the new normalisation (curly versus straight quotes, spaces, case); "
           f"{tot('b')} are found on the saved cited page already under the old rule (the flag then came from the judge-time evidence, not from the characters); {tot('c')} only on another page. "
           f"Counted once per distinct (shop, page, quote): before {len(distinct)}, after {len(d_still)} still not found, {len(d_fixed)} found.\n",
           f"Rows with an empty quote column and `quote_ok = n` (answer rows: the flag is the AND over the rule quotes): {len(comp_rows)}; of them {sum(1 for r in comp_rows if r['rule_quotes_still_not_found'] == 0 and r['rule_quotes_flagged_n'] > 0)} have every flagged rule quote found after normalising, "
           f"{sum(1 for r in comp_rows if r['rule_quotes_still_not_found'] > 0)} still have at least one rule quote not found, {sum(1 for r in comp_rows if r['rule_quotes_flagged_n'] == 0)} have no flagged per-rule quote in the files (flag from a quote since replaced or not stored). Rows: `composite_rows.csv`.\n"]
    with (DEST / "composite_rows.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["file", "line", "retailer", "intent_id", "url", "quote_ok", "rule_quotes", "rule_quotes_flagged_n", "rule_quotes_still_not_found"], extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(comp_rows)
    md += ["## Flagged quotes that are now found\n", "| file:line | shop | rule | category | quote (start) |", "|---|---|---|---|---|"]
    for e in fixed:
        md.append(f"| `{e['file']}`:{e['line']} | {e['retailer']} | {e['constraint'] or '—'} | {e['category']}{' (' + e['new_shop'] + ')' if e['new_shop'] else ''} | {e['quote'][:90].replace('|', '/')} |")
    md += ["", "## Still not found after normalisation (listed in full)\n"]
    if not still:
        md.append("None.")
    for e in still:
        md += [f"### `{e['file']}` line {e['line']}: {e['retailer']} / `{e['intent_id'][4:8]}`{' / ' + e['constraint'] if e['constraint'] else ''}\n",
               f"- page: {e['url']} (page found in the saved records: {e['cited_page_found_in_records']})",
               f"- quote, verbatim from the file: `{e['quote']}`",
               "- the quote cut at `...` and ` | ` into pieces, each tested on the cited page (new normalisation): " + "; ".join(f"`{pc}` -> {'found' if ok else 'NOT found'}" for pc, ok in seg_status(ret_of(e['retailer']), e['url'], e['quote'])),
               "- lines of the cited page that contain the quote's first word: " + (" // ".join(f"`{x}`" for x in nearest_lines(ret_of(e['retailer']), e['url'], e['quote'])) or "none"),
               f"- found on the cited page with the extra tier (information only): {e['extra_cited']}; on another page with the extra tier: {e['extra_shop'] or 'no'}", ""]
    md += ["", "## Reading the result\n",
           f"- **Category a ({tot('a')} rows)**: the quote has a straight apostrophe or quotation mark where the saved page has a curly one; the judge-time check did not normalise quotes, so these are formatting misses, not invented text. Checked one feature at a time on the cited page: the quote mapping alone finds {sum(1 for e in flagged if e['category'].startswith('a') and e['quotes_only_cited'])} of the {tot('a')}; the non-breaking and other Unicode spaces alone find {sum(1 for e in flagged if e['category'].startswith('a') and e['spaces_only_cited'])}; whitespace collapsing and case were already part of the old rule.",
           "- **Category b (5 rows: `Altezza: 30 cm` on the Dwelli Bongio Gio3 page, `Altezza modulo WC: 82 cm` on the Deghi Omega 12 module)**: the string is in the page text of the saved page under the old rule too. In the `get_product` result that the judge's tool returns, the spec table is a JSON object, so the same fact reads `\"Altezza\": \"30 cm\"` (checked for both pages), not `Altezza: 30 cm`. The most likely cause is that the judge quoted from a tool result in the `label: value` form of the page text without that page text being in its evidence. This is an inference from the formats; the judge-time evidence is not stored.",
           "- **Still not found (5 rows, 4 distinct quotes)**: see the list above. Three of them are two or three real lines of the page joined by the judge with ` | ` or `...` (each piece is on the page); they are not a contiguous substring. `Altezza bocca erogazione: 28 cm` (two first-pass rows, Deghi Mamba oro) is not on the page: the page says `Altezza: 28 cm` and the words `bocca erogazione` are not there.",
           "- Rows that stay in the list are quotes that are not a contiguous substring of any saved page text of the shop under the owner's normalisation. The extra tier says whether a further, non-requested "
           "normalisation (dashes, JSON escapes, `...` as a gap between segments) would find them; this is not applied to the count.",
           "- A quote found only on another page of the shop is counted as found but marked: the page the verdict names is not the page that holds the words."]
    (DEST / "quote_recount.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md[:60]))


if __name__ == "__main__":
    main()
