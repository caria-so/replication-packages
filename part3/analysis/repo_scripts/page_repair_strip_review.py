"""Strip review pack for the owner (no API calls, no live page; saved records and frozen verdicts only). Cases are NOT drawn here.

    python analysis/page_repair_strip_review.py   ->  results/scored_v2/page_repair_checks/strip_review.md and strip_review.csv

One card per strip candidate of commit 4631e12f (`strip_eligibility_per_pass.csv`, `script_eligible = 1`: 20 passes, 24 eligible rules). A card gives the shop, request, product, the rule(s) and fact, the judge's exact
quote, every place the fact occurs in the saved record, the proposed cut as before / after text with the separators marked, the proposed placebo clause with both lengths, and two flags:

  IMPLIED   after the cut, another place on the page still states or implies the removed fact (the same numbers next to a unit or an axis letter; the distinctive words of a text fact; another
            statement of the same measure in the remaining text). Each hit is quoted.
  CANT_CUT  the clause cannot be cut cleanly: no separator around it (flattened block), a sentence of prose that carries other information, a clause that carries more than one label or a header,
            or the fact also sits inside a prose sentence.

How the clause is found (description and schema description): the separator of the block is the one that occurs at least twice within 400 characters of the fact, in this order: ';' , a line break, ' | ',
a sentence end. The clause runs from the separator before it to the separator after it; the cut removes the clause and the separator after it (the one before it when the clause is last).
Where no separator exists the proposed cut is the fact's own span (label to unit) and the card is flagged CANT_CUT. Specification rows and structured-data fields are removed as rows. Where a row label
carries a qualifier after the measure word ('Profondità WC') the protocol's qualifier edit is shown as an alternative.
Placebo: another clause of the same block, 12 to 160 characters, containing none of the key's constraint names or the removed numbers, a neutral label preferred (colore, peso, serie ...), the length
closest to the removed clause; without a block it is a neutral specification row (flag PLACEBO_FROM_TABLE, information only).
"""
from __future__ import annotations

import csv
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "analysis"))
import evidence_lib as ev                                  # noqa: E402
from page_repair_strip_count import value_patterns         # noqa: E402

OUT = ev.OUT / "page_repair_checks"
NUM = re.compile(r"\d+(?:[.,]\d+)?")
NEUTRAL = re.compile(r"colore|colour|peso|garanzia|serie|linea|modello|confezione|finitura|codice|marca|brand|forma|origine|imballo|bianco|cromo", re.I)
STOP = set("""ceramica bianco bianca lucido lucida della delle degli dello nella nelle sono questo questa tutti tutte ogni sia che per con una uno suo sua loro dal dei del all alla alle agli può essere stato quella quello anche come più molto
dove quando solo senza sotto sopra verso circa oltre dopo prima cassetta sanitari sanitario""".split())
SEP_MARK = {"semi": "⟦;⟧", "nl": "⟦¶⟧", "pipe": "⟦|⟧", "sent": "⟦.⟧"}


def fold(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", (s or "").lower()) if unicodedata.category(c) != "Mn")


def find_span(text: str, quote: str):
    """Span of `quote` in `text`: the words of the quote in order, with any non-word characters between them (a flattened block has no colon where a table has one; a quote may drop brackets)."""
    toks = re.findall(r"\w+", quote)
    if not toks:
        return None
    m = re.search(r"\W*".join(re.escape(t) for t in toks), text, re.I)
    if not m:
        return None
    a, b = m.start(), m.end()
    q = quote.strip()
    if q and q[-1] in ")]" and b < len(text) and text[b] == q[-1]:
        b += 1                       # the quote closes a bracket its last word does not include
    if q and q[0] in "([" and a > 0 and text[a - 1] == q[0]:
        a -= 1
    return a, b


def merge(spans: list) -> list:
    out = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1]:
            out[-1] = (out[-1][0], max(out[-1][1], b))
        else:
            out.append((a, b))
    return out


SEPS = {"semi": re.compile(r"(?<!;nbsp)(?<!&[\w#])(?<!&[\w#][\w#])(?<!&[\w#][\w#][\w#])(?<!&[\w#][\w#][\w#][\w#])(?<!&[\w#][\w#][\w#][\w#][\w#])(?<!&[\w#][\w#][\w#][\w#][\w#][\w#])(?<!&[\w#][\w#][\w#][\w#][\w#][\w#][\w#]);[ \t]*"), "nl": re.compile(r"[ \t]*\n+[ \t]*"), "pipe": re.compile(r"\s\|\s"), "sent": re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-Ý<0-9])")}


def block_mode(text: str, a: int, b: int) -> str:
    w = text[max(0, a - 400): b + 400]
    c = {k: len(rx.findall(w)) for k, rx in SEPS.items()}
    for k, need in (("semi", 2), ("nl", 2), ("pipe", 2), ("sent", 1)):
        if c[k] >= need:
            return k
    return "none"


def clause_of(text: str, a: int, b: int, mode: str) -> dict:
    """The clause around the span (a, b) and the removal range."""
    if mode == "none":
        return {"mode": mode, "ls": None, "rs": None, "ca": a, "cb": b, "ra": a, "rb": b}
    seps = [(m.start(), m.end()) for m in SEPS[mode].finditer(text)]
    left = [s for s in seps if s[1] <= a]
    ls = left[-1] if left else None
    tail_semi = mode == "semi" and b > 0 and text[b - 1] == ";"
    right = [s for s in seps if s[0] >= (b - 1 if tail_semi else b)]
    rs = right[0] if right else None
    ca = ls[1] if ls else 0
    cb = rs[0] if rs else len(text)
    if mode == "sent" and cb - ca > 220:                      # a 'sentence' that long is a flattened block, not a sentence: no usable separator
        return {"mode": "none", "ls": None, "rs": None, "ca": a, "cb": b, "ra": a, "rb": b, "long_sentence": cb - ca}
    if rs:
        ra, rb = ca, rs[1]
    elif ls:
        ra, rb = ls[0], len(text)
    else:
        ra, rb = 0, len(text)
    return {"mode": mode, "ls": ls, "rs": rs, "ca": ca, "cb": cb, "ra": ra, "rb": rb}


def mark_seps(s: str, mode: str) -> str:
    if mode == "none":
        return s
    if mode == "sent":
        return SEPS["sent"].sub(lambda m: "⟦.⟧ ", s)
    return SEPS[mode].sub(lambda m: SEP_MARK[mode] + (" " if mode == "semi" else ""), s)


def window(text: str, ca: int, cb: int, ra: int, rb: int, mode: str, removed: bool) -> str:
    """Text around the clause, extended outwards to the next separator on each side (at most ~150 characters), separators marked."""
    lo = max(0, ca - 150)
    hi = min(len(text), cb + 150)
    if mode != "none":
        seps = [(m.start(), m.end()) for m in SEPS[mode].finditer(text)]
        pre = [s for s in seps if s[1] <= ca - 1 and s[1] >= lo]
        post = [s for s in seps if s[0] >= rb and s[1] <= hi + 150]
        lo = pre[-2][0] if len(pre) >= 2 else (pre[-1][0] if pre else lo)
        hi = post[1][1] if len(post) >= 2 else (post[0][1] if post else hi)
        hi = max(hi, rb)
    before = text[lo:ra]
    mid = text[ra:rb]
    after = text[rb:hi]
    if removed:
        return ("…" if lo > 0 else "") + mark_seps(before + after, mode) + ("…" if hi < len(text) else "")
    return ("…" if lo > 0 else "") + mark_seps(before, mode) + "«" + mark_seps(mid, mode) + "»" + mark_seps(after, mode) + ("…" if hi < len(text) else "")


def rule_words(D, iid) -> set:
    out = set()
    for c in D.keys[iid]["constraints"]:
        for t in re.findall(r"[a-zà-ú]{4,}", fold(c["constraint"])):
            out.add(t)
    return out


def number_tokens(quote: str) -> list:
    toks = []
    for m in NUM.finditer(quote):
        t = m.group(0)
        if len(re.sub(r"\D", "", t)) >= 2 or ("," in t or "." in t):
            toks.append(t)
    return sorted(set(toks))


def num_pat(t: str) -> str:
    t = t.replace(",", ".")
    if "." in t:
        a, b = t.split(".", 1)
        return rf"(?<![\d.,]){a}[.,]{re.escape(b)}0*(?![\d])"
    return rf"(?<![\d.,]){t}(?:[.,]0+)?(?![\d])"


CTX = re.compile(r"cm|mm|\bm\b|[x×]|\b[LPHlph]\b|lung|larg|prof|alt|misur|dimension|\bh\s?\d", re.I)


CONCEPT = {"compatibility": r"universal\w*|compatib\w*|adattabil\w*|adatt[ao]\b",
           "mounting": r"ganci\w*|gancio|appende\w*|aggancio|forare|senza fori|adesiv\w*|biadesiv\w*|ventosa"}


def implied_hits(texts: dict, quote: str, kind: str, label_root: str, ptype: set = frozenset()) -> list:
    """[(field, snippet)] of the REMAINING text that still states or implies the fact."""
    hits = []
    nums = number_tokens(quote)
    for field, text in texts.items():
        if not text:
            continue
        for t in nums:
            for m in re.finditer(num_pat(t), text):
                ctx = text[max(0, m.start() - 14): m.end() + 14]
                if CTX.search(ctx):
                    hits.append((field, f"number {t}: …{re.sub(chr(10), ' ', text[max(0, m.start() - 50): m.end() + 50])}…"))
                    break
        if kind in ("compatibility", "mounting"):
            words = sorted({w for w in re.findall(r"[a-zà-ú]{7,}", fold(quote)) if w not in STOP and w not in ("compatibilita", "compatibile", "installazione", "tipologia")
                            and not any(w[:5] == pt[:5] for pt in ptype)})
            for w in words:
                m = re.search(w[:7] if len(w) > 9 else w, fold(text))
                if m:
                    hits.append((field, f"word '{w}': …{text[max(0, m.start() - 50): m.end() + 60]}…".replace("\n", " ")))
            mm = re.search(CONCEPT[kind], fold(text))
            if mm:
                hits.append((field, f"concept '{mm.group(0)}': …{text[max(0, mm.start() - 50): mm.end() + 60]}…".replace("\n", " ")))
        if label_root:
            m = re.search(rf"{label_root}\w*[^.;\n]{{0,30}}\d", fold(text))
            if m:
                hits.append((field, f"same measure ('{label_root}'): …{text[max(0, m.start() - 20): m.end() + 40]}…".replace("\n", " ")))
    seen, out = set(), []
    for f, s in hits:
        k = (f, s[:60])
        if k not in seen:
            seen.add(k)
            out.append((f, s))
    return out[:6]


def build_card(D, r_rules: list) -> dict:
    r0 = r_rules[0]
    ret, iid, url = r0["retailer"], r0["intent_id"], r0["answer_url"]
    rec = D.rec_by_url(ret, url)
    card = {"retailer": ret, "intent_id": iid, "url": url, "rec": rec, "rules": [], "flags": set()}
    for r in r_rules:
        quote = r["quote"]
        pats = value_patterns(quote, min_digits=2)
        pats_re = [re.compile(p, re.I) for p in pats]
        rule = {"constraint": r["constraint"], "rule_text": r["rule"], "kind": r["kind"], "quote": quote, "places": [], "cuts": [], "flags": [], "notes": []}
        # ---- rows: structured data and specification table
        rows = [("structured data", i, s) for i, s in enumerate(rec.get("structured") or [])] + [(f"spec table ({s.get('surface')})", i, s) for i, s in enumerate(rec.get("spec_pairs") or [])]
        row_hits = []
        for fname, i, s in rows:
            t = f"{s.get('label')}: {s.get('value')}"
            if any(p.search(t) for p in pats_re) or (len(ev.norm(t)) > 8 and ev.norm(t) in ev.norm(quote)):
                row_hits.append((fname, i, t))
        for fname, i, t in row_hits:
            rule["places"].append((fname, t + ("   [matched on the quote]" if ev.norm(t) in ev.norm(quote) else "   [matched on the value only]")))
        # ---- text fields
        texts = {"description": rec.get("description") or ""}
        if rec.get("schema_description") and rec["schema_description"] != rec.get("description"):
            texts["schema description"] = rec["schema_description"]
        text_edits = {}                                           # field -> [(ra, rb)]
        placebo_pool = None
        removed_len = 0
        for field, text in texts.items():
            spans = []
            sp = find_span(text, quote)
            if sp:
                spans.append(sp)
            qspans = list(spans)
            for p in pats_re:
                spans += [(m.start(), m.end()) for m in p.finditer(text)]
            spans = merge(spans)
            for a, b in spans:
                mode = block_mode(text, a, b)
                c = clause_of(text, a, b, mode)
                tag = "quote" if any(qa < b and qb > a for qa, qb in qspans) else "value only"
                if c.get("long_sentence"):
                    mode = "none"
                clause = text[c["ca"]:c["cb"]]
                before = window(text, c["ca"], c["cb"], c["ra"], c["rb"], mode, False)
                new_text_preview = text[:c["ra"]] + text[c["rb"]:]
                after = window(text, c["ca"], c["cb"], c["ra"], c["rb"], mode, True)
                rule["places"].append((field, f"…{text[max(0, a - 60): b + 60]}…".replace("\n", " ") + f"   [matched on the {tag}]"))
                labels_extra = len(re.findall(r"[A-Za-zÀ-ú][A-Za-zÀ-ú ]{2,30}:", clause)) - len(re.findall(r"[A-Za-zÀ-ú][A-Za-zÀ-ú ]{2,30}:", text[a:b]))
                why = []
                if mode == "none":
                    why.append("no separator around the fact (flattened block" + (f"; the surrounding 'sentence' is {c['long_sentence']} characters of run-on text" if c.get("long_sentence") else "") + ")")
                if mode == "sent" and (len(clause) > 100 or len(clause.split()) > 14):
                    why.append(f"the fact sits in a prose sentence of {len(clause)} characters that carries other information")
                if mode in ("semi", "nl", "pipe") and len(clause) > max(2.2 * (b - a), (b - a) + 120):
                    why.append(f"the clause is {len(clause)} characters for a {b - a}-character fact: it carries other text or a header")
                if mode in ("semi", "nl", "pipe") and labels_extra >= 1:
                    why.append("the clause carries another label as well")
                if re.search(r"[a-zà-ú]{3,}\s+[a-zà-ú]{3,}\s+[a-zà-ú]{3,}\s+[a-zà-ú]{3,}", text[max(0, a - 80): a]) and mode in ("none", "sent") and not re.search(r"[A-Z][a-zà-ú]+\s*:", text[max(0, a - 25): a]):
                    why.append("the fact is inside running text, not behind a label")
                rule["cuts"].append({"field": field, "mode": mode, "clause": clause.strip(), "before": before, "after": after, "removed_chars": len(text[c["ra"]:c["rb"]]), "why": why,
                                     "span": (a, b), "range": (c["ra"], c["rb"])})
                text_edits.setdefault(field, []).append((c["ra"], c["rb"]))
                if field == "description" and removed_len == 0:
                    removed_len = len(clause.strip())
                    placebo_pool = (text, mode, (c["ra"], c["rb"]), (a, b))
        # ---- flags: cut cleanly?
        cant = [w for c in rule["cuts"] for w in c["why"]]
        if not rule["cuts"] and not row_hits:
            cant.append("the quote was not found in any field by the occurrence scan")
        if not rule["cuts"] and row_hits:
            rule["notes"].append("the fact sits only in specification rows: remove the row(s); no description edit")
        if cant:
            rule["flags"].append(("CANT_CUT", sorted(set(cant))))
        # ---- remaining text after all cuts (for IMPLIED)
        remaining = {}
        for field, text in texts.items():
            t = text
            for ra, rb in sorted(merge(text_edits.get(field, [])), reverse=True):
                t = t[:ra] + t[rb:]
            remaining[field] = t
        removed_rows = {(f, i) for f, i, _ in row_hits}
        for fname, i, s in rows:
            if (fname, i) not in removed_rows:
                remaining[f"{fname} #{i}"] = f"{s.get('label')}: {s.get('value')}"
        remaining["title"] = rec.get("title") or ""
        remaining["breadcrumb"] = " > ".join(rec.get("breadcrumb") or [])
        root = ""
        m = re.match(r"(profondit|larghezz|lunghezz|altezz|dimension|misur)", fold(r["constraint"]))
        if m:
            root = m.group(1)[:6]
        ptype = {w[:5] for w in re.findall(r"[a-zà-ú]{4,}", fold(D.keys[iid]["product_type"]))}
        imp = implied_hits(remaining, quote, r["kind"], root, ptype)
        # a measure-word hit that is only the removed clause's own label elsewhere in spec rows is still reported: the owner decides
        rule["implied"] = imp
        rule["implied_title"] = any(f in ("title", "breadcrumb") for f, _ in imp)
        if imp:
            rule["flags"].append(("IMPLIED", [f"{f}: {s}" for f, s in imp]))
        # ---- qualifier alternative
        for fname, i, t in row_hits:
            lab = t.split(":")[0]
            mm = re.match(r"^(profondit\w*|larghezz\w*|altezz\w*|lunghezz\w*)\s+(\S.*)$", lab, re.I)
            if mm:
                rule["notes"].append(f"alternative cut (protocol's qualifier edit) on `{fname}`: `{t}` -> `{mm.group(1)}:{t.split(':', 1)[1]}`")
        # ---- placebo
        rw = rule_words(D, iid)
        fact_nums = number_tokens(quote)
        pl = None
        if placebo_pool and placebo_pool[1] != "none":
            text, mode, (ra, rb), (a, b) = placebo_pool
            seps = [(m.start(), m.end()) for m in SEPS[mode].finditer(text)]
            bounds = [0] + [x for s in seps for x in s] + [len(text)]
            cl = []
            prev_end = 0
            for s0, s1 in seps + [(len(text), len(text))]:
                cl.append((prev_end, s0))
                prev_end = s1
            cands = []
            for ca, cb in cl:
                t = text[ca:cb].strip()
                if not (12 <= len(t) <= 160) or (ca < rb and cb > ra):
                    continue
                f = fold(t)
                if any(w in f for w in rw) or any(re.search(num_pat(n), t) for n in fact_nums):
                    continue
                if "<" in t and ">" in t:
                    continue
                cands.append((0 if NEUTRAL.search(t) else 1, abs(len(t) - removed_len), ca, ca, cb, t))
            if cands:
                cands.sort()
                _, _, _, ca, cb, t = cands[0]
                pl = {"text": t, "len": len(t), "from": f"same block, {mode} separator", "range": (ca, cb), "alt_n": len(cands)}
        if pl is None:
            cand = []
            for fname, i, s in [x for x in rows if (x[0], x[1]) not in removed_rows]:
                t = f"{s.get('label')}: {s.get('value')}"
                f = fold(t)
                if any(w in f for w in rw) or any(re.search(num_pat(n), t) for n in fact_nums) or not (8 <= len(t) <= 160):
                    continue
                cand.append((0 if NEUTRAL.search(t) else 1, abs(len(t) - (removed_len or max((len(t2) for _, _, t2 in row_hits), default=30))), t, fname))
            if cand:
                cand.sort()
                pl = {"text": cand[0][2], "len": len(cand[0][2]), "from": f"specification row ({cand[0][3]}); no clause block to take it from", "alt_n": len(cand)}
                rule["flags"].append(("PLACEBO_FROM_TABLE", ["no usable clause in a separated block"]))
        rule["placebo"] = pl
        rule["removed_len"] = removed_len or max((len(t) for _, _, t in row_hits), default=0)
        card["rules"].append(rule)
        card["flags"] |= {f for f, _ in rule["flags"]}
    return card


def render(D, cards: list) -> tuple:
    L = ["# Strip review pack: candidates of `4631e12f`, for the owner\n",
         "No API call, no live page, no case drawn. `analysis/page_repair_strip_review.py`; machine-readable summary `strip_review.csv`. One card per script-eligible pass (`strip_eligibility_per_pass.csv`), "
         "one block per eligible rule. Every text is read from the saved record (`harness/records/*_s2`) and the frozen per-rule verdicts. Markers: `«…»` the clause that would be cut; `⟦;⟧` `⟦¶⟧` `⟦|⟧` `⟦.⟧` the "
         "separators of the block (semicolon, line break, bar, sentence end); `…` text omitted. The cut removes the clause and the separator after it (before it if the clause is last).\n",
         "Flags: **IMPLIED** = after the cut a remaining place still states or implies the removed fact (quoted); **CANT_CUT** = the clause cannot be cut cleanly (reason given). `PLACEBO_FROM_TABLE` is information only.\n"]
    summary = Counter()
    csvrows = []
    body = []
    for n, c in enumerate(cards, 1):
        rec = c["rec"]
        ret, iid = c["retailer"], c["intent_id"]
        shop = ret[:-3]
        f_card = sorted(c["flags"] - {"PLACEBO_FROM_TABLE"})
        summary["cards"] += 1
        key = "+".join(f_card) if f_card else "no flag"
        summary[key] += 1
        for fl in f_card:
            summary["with " + fl] += 1
        if any(r.get("implied_title") for r in c["rules"]):
            summary["IMPLIED via title or breadcrumb"] += 1
        if "IMPLIED" in f_card and not any(r.get("implied_title") for r in c["rules"]):
            summary["IMPLIED without title or breadcrumb"] += 1
        body += [f"## Card {n}: {shop} `{iid[4:8]}`  ·  flags: {', '.join(f_card) or 'none'}\n",
                 f"- **Shop:** {shop}; **request:** `{iid}`: {D.text[iid]}",
                 f"- **Product:** {rec['title']} (record `{rec['id']}`; {c['url']})",
                 f"- **Key hard rules:** " + "; ".join(f"`{x['constraint']}`: {x['rule']}" for x in D.hard(iid)), ""]
        for k, r in enumerate(c["rules"], 1):
            fl = ", ".join(f for f, _ in r["flags"] if f != "PLACEBO_FROM_TABLE") or "none"
            body += [f"### Card {n}, rule {k}: `{r['constraint']}` ({r['kind']})  ·  flags: {fl}\n",
                     f"- **Rule:** {r['rule_text']}",
                     f"- **Fact, as the judge quoted it (verbatim):**", "", "```", r["quote"], "```", "",
                     f"- **Every place it occurs ({len(r['places'])}):**"]
            for fname, t in r["places"]:
                body.append(f"  - {fname}: `{t}`")
            if not r["places"]:
                body.append("  - none found by the scan")
            body += [""]
            if r["cuts"]:
                body.append("- **Proposed cut:**")
                for i, cu in enumerate(r["cuts"], 1):
                    body += ["", f"  Place {i}: {cu['field']}; separator of the block: `{cu['mode']}`; {cu['removed_chars']} characters removed.", "",
                             "  Before:", "", f"  > {cu['before']}", "", "  After:", "", f"  > {cu['after']}", ""]
            rowp = [(f, t) for f, t in r["places"] if f.startswith("spec table") or f == "structured data"]
            if rowp:
                body.append("- **Rows removed:** " + "; ".join(f"{f}: `{t}`" for f, t in rowp))
            for nt in r["notes"]:
                body.append(f"- Note: {nt}")
            pl = r["placebo"]
            if pl:
                body.append(f"- **Placebo clause** ({pl['from']}; {pl['alt_n']} usable candidates): `{pl['text']}`  ·  length removed fact/clause **{r['removed_len']}** characters, placebo **{pl['len']}** characters")
            else:
                body.append(f"- **Placebo clause:** none found (no clause or row free of the key's constraint words); length of the removed fact/clause {r['removed_len']} characters")
            for f, why in r["flags"]:
                if f == "PLACEBO_FROM_TABLE":
                    continue
                body.append(f"- **FLAG {f}:** " + (" | ".join(why)))
            body.append("")
            for f, _ in r["flags"]:
                summary["rule-level " + f] += 1
            csvrows.append({"card": n, "shop": shop, "request": iid, "product_id": rec["id"], "constraint": r["constraint"], "kind": r["kind"], "quote": r["quote"], "places": len(r["places"]),
                            "separator_modes": "|".join(sorted({cu["mode"] for cu in r["cuts"]})), "removed_chars": r["removed_len"], "placebo": pl["text"] if pl else "", "placebo_chars": pl["len"] if pl else "",
                            "IMPLIED": int(any(f == "IMPLIED" for f, _ in r["flags"])), "CANT_CUT": int(any(f == "CANT_CUT" for f, _ in r["flags"])), "accept_reject": ""})
        body += ["---", ""]
    L += ["## Summary\n", "| card | shop | request | rules | flags |", "|---|---|---|---|---|"]
    for n, c in enumerate(cards, 1):
        L.append(f"| {n} | {c['retailer'][:-3]} | `{c['intent_id'][4:8]}` | {', '.join('`' + r['constraint'] + '`' for r in c['rules'])} | {', '.join(sorted(c['flags'] - {'PLACEBO_FROM_TABLE'})) or '-'} |")
    L += ["", f"Cards: **{summary['cards']}**. By flag: no flag **{summary['no flag']}**; IMPLIED only **{summary['IMPLIED']}**; CANT_CUT only **{summary['CANT_CUT']}**; both **{summary['CANT_CUT+IMPLIED']}**. "
          f"Cards with IMPLIED: {summary['with IMPLIED']} (via the title or breadcrumb: {summary['IMPLIED via title or breadcrumb']}; other places only: {summary['IMPLIED without title or breadcrumb']}); with CANT_CUT: {summary['with CANT_CUT']}. Rules: {sum(len(c['rules']) for c in cards)} "
          f"(IMPLIED {summary['rule-level IMPLIED']}, CANT_CUT {summary['rule-level CANT_CUT']}, placebo from a table row {summary['rule-level PLACEBO_FROM_TABLE']}).\n"]
    L += body
    L += ["## Owner decision\n", "Fill the last column: `accept` (the cut is clean and no neighbour implies the fact), `accept with change` (say which), or `reject`.\n",
          "| card | shop | request | rule | flags | accept / reject |", "|---|---|---|---|---|---|"]
    for n, c in enumerate(cards, 1):
        for r in c["rules"]:
            L.append(f"| {n} | {c['retailer'][:-3]} | `{c['intent_id'][4:8]}` | `{r['constraint']}` | {', '.join(f for f, _ in r['flags'] if f != 'PLACEBO_FROM_TABLE') or '-'} |  |")
    return "\n".join(L) + "\n", summary, csvrows


def main() -> None:
    D = ev.Data()
    per = {(r["retailer"], r["intent_id"]): r for r in ev.read(OUT / "strip_eligibility_per_pass.csv") if r["script_eligible"] == "1"}
    rules = [r for r in ev.read(OUT / "strip_eligibility_rules.csv") if r["script_eligible"] == "1"]
    assert len(per) == 20 and len(rules) == 24, (len(per), len(rules))
    cards = []
    for key in sorted(per, key=lambda k: (k[0], k[1])):
        cards.append(build_card(D, [r for r in rules if (r["retailer"], r["intent_id"]) == key]))
    md, summary, csvrows = render(D, cards)
    (OUT / "strip_review.md").write_text(md, encoding="utf-8")
    with (OUT / "strip_review.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(csvrows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(csvrows)
    print(dict(summary))


if __name__ == "__main__":
    main()
