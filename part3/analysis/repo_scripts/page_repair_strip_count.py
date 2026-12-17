"""Page-repair protocol, free check 1: strip eligibility count (no API calls, no live sites; saved records and frozen verdicts only).

    python analysis/page_repair_strip_count.py

Pool: GPT-5.5 (draw 0) `answer_pass` rows of results/scored_v2/final_judged.csv (58). For each hard rule of such a pass, the judge's per-rule verdict and quote are read
(judged_<shop>_constraints.csv, replaced by rejudge_rules.csv where a rule was re-judged; the same lookup the evidence cards use).

Kind of a rule = a recorded script rule on the key's constraint NAME (not on the rule text), first match wins:
    compatibility  compatib
    mounting       fissagg | installaz | aggancio | montagg | ancoragg | posa | incasso
    measure        misur | profondit | larghezz | lunghezz | altezz | dimension | ingombro | spessor | diametr | interasse | capacit | portata | peso | litri
                   ("what a measurement measures" and "a unit" are both facts about a measured value; `has_unit` marks a quote that carries a unit)
    other          every other constraint (tipo, budget/prezzo, materiale, forma, apertura, scarico, finitura ...): not in the four kinds, never a strip candidate
Where each fact sits = the fields of the saved record that contain the judge's quote (evidence_lib.locate). Where else the VALUE occurs = a scan of the number+unit (or the quoted words)
in every field of the saved record. Status of a candidate rule:
    table_only        located only in spec table / structured data, and the value occurs nowhere else          -> clean strip (remove row or qualifier)
    removable_multi   located in spec table / structured / description, value also in the description          -> strip needs several removals, none in the title
    in_title          the quote or the value also sits in the title (or breadcrumb)                              -> dropped (the title is not rewritten)
    not_located       the judge's quote is not found in any field of the saved record                           -> needs the owner's reading, not counted as eligible
`script_eligible` = table_only or removable_multi. The owner still confirms each fact on the saved page and that it can be removed (protocol, "Size"); this count is the upper bound the script can give.
"""
from __future__ import annotations

import collections
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
import evidence_lib as ev                          # noqa: E402

OUT = ev.OUT / "page_repair_checks"

KIND_RULES = [("compatibility", r"compatib"), ("mounting", r"fissagg|installaz|aggancio|montagg|ancoragg|posa|incasso"),
              ("measure", r"misur|profondit|larghezz|lunghezz|altezz|dimension|ingombro|spessor|diametr|interasse|capacit|portata|peso|litri")]
UNIT = re.compile(r"\d[\d.,]*\s*(?:cm|mm|m|l|lt|litri|kg|g|w|v|mq|m2|m²|bar)\b", re.I)


def kind_of(constraint: str) -> str:
    c = ev.norm(constraint)
    for k, rx in KIND_RULES:
        if re.search(rx, c):
            return k
    return "other"


NUM = r"\d+(?:[.,]\d+)?"
GROUP = re.compile(rf"{NUM}(?:\s*[x×*]\s*(?:h\s*)?{NUM})+", re.I)          # 60 x 90, 80x120x195, 37 x 48 x h 29


def _num(n: str) -> str:
    """One number, tolerant of a decimal comma or point and a trailing ',0' (9,0 == 9)."""
    n = n.replace(",", ".")
    if "." in n:
        a, b = n.split(".", 1)
        return rf"{a}(?:[.,]{re.escape(b)}0*)?" if b.strip("0") else rf"{a}(?:[.,]0+)?"
    return rf"{n}(?:[.,]0+)?"


def value_patterns(quote: str, min_digits: int = 1) -> list:
    """Strings whose other occurrences matter. Dimension groups ('60 x 90', 'L 37 x P 48 x H 29') are searched with any x/× separator and spacing;
    a lone number is searched only next to a unit ('48 cm', 'cm 48', '820 mm'), never bare; a text fact (no number) is searched as the quoted words after the last ': '."""
    q = re.sub(r"\b(?:L|P|H|larg\w*|prof\w*|alt\w*)\b\.?\s*(?=\d)", "", quote, flags=re.I)        # drop axis letters so '37 x P 48' reads '37 x 48'
    pats, used = [], []
    for m in GROUP.finditer(q):
        nums = re.findall(NUM, m.group(0))
        pats.append(r"(?<![\d.,])" + r"\s*[x×*]\s*(?:[a-z]\s*)?".join(_num(n) for n in nums) + r"(?![\d])")
        used.append(m.span())
    for m in re.finditer(rf"(?<![\d.,x×*])({NUM})(?![\d.,]*\s*[x×*]\s*\d)", q):
        if any(a <= m.start() < b for a, b in used):
            continue
        if len(re.sub(r"\D", "", m.group(1))) < min_digits:
            continue
        tail, head = q[m.end():m.end() + 8], q[max(0, m.start() - 8):m.start()]
        u = re.match(r"\s*(cm|mm|m|l|lt|litri|kg|w|v|bar)\b", tail, re.I)
        h = re.search(r"\b(cm|mm)\.?\s*$", head, re.I)
        if u or h:
            n = _num(m.group(1))
            pats.append(rf"(?<![\d.,]){n}\s*(?:cm|mm|m|l|lt|litri|kg|w|v|bar)\b|\b(?:cm|mm)\.?\s*{n}(?![\d])")
    if pats:
        return pats
    v = quote.split(": ")[-1].strip()
    return [r"\s+".join(re.escape(w) for w in v.split())] if 3 <= len(v) <= 80 else []


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    D = ev.Data()
    passes = [r for r in D.F if r["model"] == "gpt_d0" and r["outcome"] == "answer_pass"]
    rows, per_pass = [], {}
    for r in passes:
        ret, iid, url = r["retailer"], r["intent_id"], r["answer_url"]
        rec = D.rec_by_url(ret, url)
        key = (ret, iid)
        per_pass[key] = {"retailer": ret, "intent_id": iid, "answer_url": url, "record_found": int(rec is not None), "hard_rules": [], "cand": []}
        for c in D.hard(iid):
            name = c["constraint"]
            k = kind_of(name)
            j = D.rule.get((ret, ev.norm_url(url), iid, name), {})
            quote = (j.get("quote") or "").strip()
            row = {"retailer": ret, "intent_id": iid, "answer_url": url, "constraint": name, "rule": c["rule"], "kind": k, "judge_verdict": j.get("verdict", ""),
                   "judge_source": j.get("src", ""), "quote": quote, "has_unit": int(bool(UNIT.search(quote))), "found_in": "", "value_also_in": "", "description_snippet": "", "status": "", "script_eligible": 0}
            per_pass[key]["hard_rules"].append(name)
            if k != "other":
                if rec is None:
                    row["status"] = "record_not_found"
                elif j.get("verdict") != "pass" or not quote:
                    row["status"] = "no_pass_quote"
                else:
                    where = ev.locate(rec, quote)
                    row["found_in"] = "; ".join(where)
                    pats = value_patterns(quote)
                    scan = ev.scan(rec, pats) if pats else {}
                    other = sorted({f for hits in scan.values() for f, _ in hits})
                    row["value_also_in"] = "; ".join(other)
                    snip = [t for hits in scan.values() for f, t in hits if f == "description"]
                    row["description_snippet"] = snip[0] if snip else ""
                    if not where:
                        row["status"] = "not_located"
                    elif any(f in ("title", "breadcrumb") for f in where + other):
                        row["status"] = "in_title"
                    elif "description" in other or "description" in where or "schema description" in other:
                        row["status"] = "removable_multi"
                    else:
                        row["status"] = "table_only"
                    row["script_eligible"] = int(row["status"] in ("table_only", "removable_multi"))
                if row["script_eligible"]:
                    per_pass[key]["cand"].append(name)
            rows.append(row)

    fields = ["retailer", "intent_id", "answer_url", "constraint", "rule", "kind", "judge_verdict", "judge_source", "quote", "has_unit", "found_in", "value_also_in", "description_snippet", "status", "script_eligible"]
    with (OUT / "strip_eligibility_rules.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    typed = collections.defaultdict(set)
    for r in rows:
        if r["kind"] != "other":
            typed[(r["retailer"], r["intent_id"])].add(r["kind"])
    elig = {k for k, v in per_pass.items() if v["cand"]}
    clean = {(r["retailer"], r["intent_id"]) for r in rows if r["status"] == "table_only"}
    multi = {(r["retailer"], r["intent_id"]) for r in rows if r["status"] == "removable_multi"}
    notloc = {(r["retailer"], r["intent_id"]) for r in rows if r["status"] == "not_located"}
    st = collections.Counter(r["status"] for r in rows if r["kind"] != "other")
    kinds_rows = collections.Counter(r["kind"] for r in rows)
    pc = [{"retailer": k[0], "intent_id": k[1], "answer_url": v["answer_url"], "has_rule_of_four_kinds": int(k in typed), "kinds": "|".join(sorted(typed.get(k, []))),
           "script_eligible": int(k in elig), "eligible_rules": "|".join(v["cand"]),
           "statuses": "|".join(sorted({r["status"] for r in rows if (r["retailer"], r["intent_id"]) == k and r["kind"] != "other"}))} for k, v in sorted(per_pass.items())]
    with (OUT / "strip_eligibility_per_pass.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(pc[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(pc)

    shop_all = collections.Counter(k[0] for k in per_pass)
    shop_el = collections.Counter(k[0] for k in elig)
    kind_el = collections.Counter(r["kind"] for r in rows if r["script_eligible"])
    L = []
    L.append("# Strip arm: free eligibility count\n")
    L.append("No API call, no live page: saved records (`harness/records/*_s2`) and the frozen per-rule verdicts. Script: `analysis/page_repair_strip_count.py`; rows: `strip_eligibility_rules.csv` (one per pass and hard rule), `strip_eligibility_per_pass.csv` (one per pass).\n")
    L.append(f"Pool: {len(passes)} GPT-5.5 (draw 0) `answer_pass` rows of `final_judged.csv`; all {len(passes)} were judged per hard rule.\n")
    L.append("## Result\n")
    L.append("| step | passes |\n|---|---|")
    L.append(f"| passes in the pool | {len(per_pass)} |")
    L.append(f"| with at least one hard rule of the four kinds (measure, compatibility, mounting; unit counted in measure) | {len(typed)} |")
    L.append(f"| of those, with a rule whose fact is removable by the script's test (`table_only` or `removable_multi`) | **{len(elig)}** |")
    L.append(f"|   of which a clean strip exists (`table_only`: spec table or structured data only, value nowhere else) | {len(clean)} |")
    L.append(f"|   of which only a multi-place strip (`removable_multi`: value also in the description) | {len(multi - clean)} |")
    L.append(f"| rule of the four kinds but dropped (`in_title`: fact or value in title or breadcrumb) | {len({(r['retailer'], r['intent_id']) for r in rows if r['status'] == 'in_title'} - elig)} |")
    L.append(f"| rule of the four kinds but the judge's quote is not found in the record (`not_located`, owner must read) | {len(notloc - elig)} |")
    L.append(f"| no rule of the four kinds (only type, budget, material, shape, opening, drain, finish ...) | {len(per_pass) - len(typed)} |\n")
    L.append(f"Protocol threshold: the strip arm runs only if at least 6 are eligible after the owner's confirmation. Script-level upper bound: **{len(elig)}**; clean-strip only (lower bound before owner reading): **{len(clean)}**. ")
    L.append(f"Passes with a `not_located` quote that the owner could still rescue: {len(notloc - elig)}.\n")
    L.append("Rule rows by status (rules of the four kinds only): " + ", ".join(f"{k} {v}" for k, v in sorted(st.items())) + ".\n")
    L.append("Hard rules of the 58 passes by kind: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds_rows.items())) + ".\n")
    L.append("## By shop\n")
    L.append("| shop | passes | script-eligible |\n|---|---|---|")
    for s in sorted(shop_all):
        L.append(f"| {s} | {shop_all[s]} | {shop_el.get(s, 0)} |")
    L.append("\n## Eligible rules by kind\n")
    L.append("| kind | rules |\n|---|---|")
    for k, v in sorted(kind_el.items()):
        L.append(f"| {k} | {v} |")
    L.append("\n## Where the fact sits (eligible rules)\n")
    wh = collections.Counter(r["found_in"] for r in rows if r["script_eligible"])
    L.append("| field(s) containing the quote | rules |\n|---|---|")
    for k, v in wh.most_common():
        L.append(f"| {k} | {v} |")
    L.append("\n## Caveats\n")
    L.append("- The kind of a rule comes from the key's constraint *name* by the recorded keyword table above; a name outside the table (for example `apertura`, `scarico nascosto`, `materiale`) is `other` and never a candidate.")
    L.append("- `script_eligible` is an upper bound for the freeze: the owner still reads each fact on the saved page. A judge quote that sits in a spec row can still be re-derivable from the rest of the page (family name, description wording); the scan covers the value (number+unit, or the quoted words), not a paraphrase.")
    L.append("- The strip candidates are 'passes where a stated fact decided a rule'. Whether the fact is *needed* (the agent could not have answered without it) is what the strip run measures.")
    (OUT / "strip_eligibility.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:20]))


if __name__ == "__main__":
    main()
