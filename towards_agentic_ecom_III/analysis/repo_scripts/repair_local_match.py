"""Repair feasibility, local part: match the repair pool's candidate products across the eight saved catalogues by EAN, then by manufacturer code.

No API call, no live page, no model. Reads harness/records/*_s2 (the frozen catalogues) and the frozen decline filter.

Candidates, per the page-repair protocol (pool step 2):
  * declines with no known fitting product: the first 3 hits of the frozen decline filter for the pair, in the filter's own order (rank desc, id);
  * unverifiable answers: the product the agent named.
Identifiers read from a record (nothing is guessed):
  EAN: structured `gtin`; spec label `EAN(s)`.
  manufacturer code: structured `mpn`; spec labels `Codice produttore|articolo|prodotto|Geberit|Paffoni|fornitore` and plain `Codice`; Jo-Bagno's `sku`
  (its records carry the maker's code there, e.g. `Codice produttore` == `sku`). A shop's own article number (OBI, Iperceramica, Deghi sku) is not used.
A code counts if it has >= 5 characters and a digit (after upper-casing and dropping everything but letters and digits).

python analysis/repair_local_match.py   ->  results/scored_v2/page_repair_checks/matches.csv, matches.md
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis"))
import evidence_lib as ev                         # noqa: E402
from harness import decline_filter as DF          # noqa: E402
from harness.index import fold                    # noqa: E402

OUT = ev.OUT / "page_repair_checks"
SHOPS = ["bagnodistile", "deghi", "dwelli", "ikea", "inbagno", "iperceramica", "jobagno", "obi"]
CODE_LABELS = re.compile(r"^(codice( produttore| articolo| prodotto| geberit| paffoni| fornitore)?|codice produttore)$", re.I)
EAN_LABEL = re.compile(r"^EAN\(s\)$", re.I)


def norm_code(s: str) -> str:
    return re.sub(r"[^A-Z0-9]", "", s.upper())


def ok_code(c: str) -> bool:
    return len(c) >= 5 and any(ch.isdigit() for ch in c)


def ean_of(s: str):
    d = re.sub(r"\D", "", s)
    d = d.lstrip("0")
    return d if 8 <= len(d) <= 14 and len(set(d)) > 2 else None


def ids_of(rec: dict, shop: str) -> dict:
    eans, codes = {}, {}
    for a in rec.get("structured") or []:
        att, val = a.get("attribute"), str(a.get("value") or "")
        if att == "gtin":
            e = ean_of(val)
            if e:
                eans[e] = "structured gtin"
        if att == "mpn":
            c = norm_code(val)
            if ok_code(c):
                codes[c] = "structured mpn"
        if att == "sku" and shop == "jobagno":
            c = norm_code(val)
            if ok_code(c):
                codes[c] = "jobagno sku"
    for p in rec.get("spec_pairs") or []:
        lab, val = (p.get("label") or "").strip(), str(p.get("value") or "")
        if EAN_LABEL.match(lab):
            for part in re.split(r"[,;/ ]+", val):
                e = ean_of(part)
                if e:
                    eans[e] = "spec EAN(s)"
        elif CODE_LABELS.match(lab):
            for part in re.split(r"[;,]", val):
                c = norm_code(part)
                if ok_code(c):
                    codes[c] = f"spec '{lab}'"
    return {"ean": eans, "code": codes}


def brand_of(rec: dict) -> str:
    for a in rec.get("structured") or []:
        if a.get("attribute") == "brand":
            return str(a.get("value") or "")
    for p in rec.get("spec_pairs") or []:
        if (p.get("label") or "").strip().lower() == "marca":
            return str(p.get("value") or "").strip(" ;|")
    return ""


def load_all():
    recs = {s: DF.load_records(s + "_s2") for s in SHOPS}
    index = {"ean": defaultdict(list), "code": defaultdict(list)}
    for s, rs in recs.items():
        for r in rs:
            for kind, d in ids_of(r, s).items():
                for k, src in d.items():
                    index[kind][k].append((s, r, src))
    return recs, index


def candidates(D, recs, flt, pool):
    out = []
    byurl = {s: {r["url"]: r for r in rs} for s, rs in recs.items()}
    fj = {(r["model"], r["retailer"], r["intent_id"]): r for r in D.F}
    for p in pool:
        shop, rid = p["shop"], p["request_id"]
        if p["group"] == "decline_no_known_fit":
            hs = DF.hits_for(recs[shop], flt[rid])
            assert len(hs) == int(p["n_filter_hits"]), (shop, rid)
            for i, (r, _, rank) in enumerate(hs[:3], 1):
                out.append({"pair": p, "source": f"filter hit {i} of {len(hs)} (rank {rank})", "rec": r, "n_hits": len(hs)})
        else:
            url = fj[("gpt_d0", shop + "_s2", rid)]["answer_url"]
            r = byurl[shop].get(url) or next((x for x in recs[shop] if x["canonical"] == url), None)
            assert r, (shop, rid, url)
            out.append({"pair": p, "source": "the product the agent named", "rec": r, "n_hits": 0})
    return out


# Keyword probes for the fact each request's decline/answer could not verify (read from the judge's reason and the frozen key). A probe only LOCATES text;
# every hit is read by hand and the verdict is recorded in READ below. No probe hit means "not stated" only in the sense that the page has none of these words.
FACT = {
    "00dd": ("height of the spout above the counter, at least 28 cm", r"(altezza|h\.?)\s*(della\s+)?(bocca|becco|erogazione|canna|beccuccio)[^.;|\n]{0,40}\d|(bocca|becco|canna|beccuccio)[^.;|\n]{0,30}\d+(?:[.,]\d+)?\s*cm|sporgenza"),
    "8fe8": ("swivel spout and fit with a sink recessed 5 cm at 33 cm", r"girevole|orientabile|incassat[oa][^.;|\n]{0,40}\d\s*cm|compatibil[^.;|\n]{0,40}lavabo"),
    "33d6": ("tempered glass and rectangular shape", r"vetro (temprato|temperato)|rettangolar"),
    "41fd": ("installation height of the channel, at most 65 mm", r"altezza (di )?(installazione|minima|totale|d'ingombro)[^.;|\n]{0,25}\d|ingombro[^.;|\n]{0,20}\d"),
    "ad1c": ("two of the three outlets at the same time", r"(2|due) (utenze|uscite|funzioni)[^.;|\n]{0,30}(contemporane|simultane)|contemporane|simultane"),
    "d0b2": ("under-counter (sottopiano) mounting", r"sottopiano|sotto piano"),
    "da7b": ("concealed or integrated drain", r"scarico\s+(nascosto|integrato|a scomparsa)|piletta\s+(nascosta|integrata)"),
    "ef3a": ("remembers the on state after a power cut, or a mechanical toggle", r"memoria|riaccend|ripristino|riavvio|levetta|riprende"),
    "46ad": ("square tileable channel, no grille, no stainless plate", r"canalina[^.;|\n]{0,40}quadrat|senza griglia|piastrellabile"),
    "645e": ("which side the door opens on (short 80 / long 120)", r"apertura[^.;|\n]{0,30}(lato|corto|lungo)|lato (corto|lungo)|ingresso[^.;|\n]{0,20}lato"),
    "971a": ("flat bottom", r"fondo\s+(della vasca\s+)?(è\s+)?piatto"),
    "e083": ("drain and inlet at the centre", r"(scarico|carico)[^.;|\n]{0,30}(centrale|al centro)|centrale[^.;|\n]{0,20}scarico"),
    "1d5e": ("total installation height at most 1200 mm, or compatibility with Pozzi Ginori Easy 02", r"altezza\s+(totale\s+)?(di\s+)?installazione|altezza\s+(modulo|telaio|struttura)[^.;|\n]{0,12}\d|pozzi ginori|easy ?02|\b1[0-2]\d\d\s*mm|altezza\s+1[0-2]\d\s*cm"),
    "8148": ("drain position on the left", r"(piletta|scarico)[^.;|\n]{0,30}(sinistra|destra|centr)"),
    "8994": ("connections: inlet top and outlet bottom (or the reverse)", r"attacch[^.;|\n]{0,60}(alto|basso)|(entrata|ingresso|uscita)[^.;|\n]{0,30}(alto|basso)|interasse"),
    "dd98": ("central drain and double cushion (with a side panel)", r"(scarico)[^.;|\n]{0,30}centr|cuscin|poggiatest"),
    "621b": ("polished stainless steel structure", r"inox[^.;|\n]{0,20}lucid|lucid[^.;|\n]{0,20}inox"),
    "b5e0": ("compatible with Alto cabins or curved walls with pivot", r"compatibil[^.;|\n]{0,60}(alto|curv|snodo)|snodo"),
    "b9f7": ("several jets at the same time", r"contemporane|simultane|più getti|indipendent"),
    "9c02": ("installable before the screed", r"massetto"),
    "c1b6": ("entrance in the centre or at the back", r"ingresso[^.;|\n]{0,30}(central|poster)|apertura[^.;|\n]{0,20}central"),
}


def fields_of(rec: dict) -> list:
    f = [("title", rec.get("title") or ""), ("breadcrumb", " > ".join(rec.get("breadcrumb") or []))]
    f += [(f"structured {a.get('label')}", str(a.get("value") or "")) for a in rec.get("structured") or []]
    f += [(f"spec {p.get('label')}", f"{p.get('label')}: {p.get('value')}") for p in rec.get("spec_pairs") or []]
    f += [("variant", v.get("label") or "") for v in rec.get("variants") or []]
    f += [("description", rec.get("description") or ""), ("schema description", rec.get("schema_description") or "")]
    return f


def probe(rec: dict, rule_short: str):
    """-> list of (field, quote) where the probe's words occur; quote = the clause, taken verbatim from the record."""
    rx = re.compile(FACT[rule_short][1], re.I)
    hits, seen = [], set()
    for name, text in fields_of(rec):
        for m in rx.finditer(text):
            a = max([text.rfind(c, 0, m.start()) for c in ".;|\n"] + [-1]) + 1
            b = min([i for i in (text.find(c, m.end()) for c in ".;|\n") if i >= 0] + [len(text)])
            q = text[a:b].strip()
            q = q if len(q) <= 300 else text[max(0, m.start() - 120): m.end() + 120].strip()
            if q and q not in seen:
                seen.add(q)
                hits.append((name, q))
    return hits


def quote_in_record(rec: dict, q: str) -> bool:
    w = lambda s: re.sub(r"\s+", " ", s).strip()
    return any(w(q) in w(t) for _, t in fields_of(rec))


# Hand-read verdicts for probe hits: (request_short, candidate shop, matched record id) -> (verdict, note). Filled after reading each hit.
READ: dict = {
    ("1d5e", "inbagno", "eb6e68681120"): ("no", "Beyond that: this is a cistern for a floor-standing WC (wc a pavimento; the Inbagno page says it is not suitable for plasterboard walls), so the candidate already fails the rule for a suspended-WC cistern; the Deghi page lists a height of 61,5 cm for the cistern only, not a total installation height, and nothing on Pozzi Ginori Easy 02."),
    ("1d5e", "inbagno", "b68b92b6659c"): ("partial", "Omega 12 module: the Deghi page gives the module height (82 cm), which the judge's earlier reading of the Oli 820 ('H 82 cm, cassette only') did not accept as the total installation height; "
                                         "Inbagno's own page already states 82 cm, so this height was not missing. Nothing on either page about Pozzi Ginori Easy 02 or its connection dimensions. Information only (hit 28 of 104)."),
    ("1d5e", "inbagno", "d8eb658e0699"): ("partial", "Combifix Sigma 8 module: the Deghi page states a height of 109 cm (title and specification row), which the Inbagno page does not; whether a module height counts as the total installation height "
                                         "(at most 1200 mm) is the owner's call. The second rule (compatibility with Pozzi Ginori Easy 02, or its connection dimensions) is not stated on the Deghi page. Information only (hit 52 of 104)."),
}


def short_ids(d: dict) -> str:
    return "; ".join(f"{k} ({v})" for k, v in d.items())


def main() -> None:
    D = ev.Data()
    DF.require_filters()
    flt = DF.load_filters()
    recs, index = load_all()
    pool = ev.read(OUT / "repair_pool_frozen.csv")
    assert len(pool) == 48
    cands = candidates(D, recs, flt, pool)
    rows, per_cand = [], []

    def match_rows(shop, rec):
        ids = ids_of(rec, shop)
        found = []
        for kind in ("ean", "code"):
            for k, src_here in ids[kind].items():
                for s2, r2, src2 in index[kind][k]:
                    if s2 != shop:
                        found.append((kind, k, src_here, s2, r2, src2))
        # EAN first: keep the code match only if the same record was not already matched by EAN
        seen, out = set(), []
        for f in sorted(found, key=lambda f: f[0] != "ean"):
            if (f[3], f[4]["id"]) not in seen:
                seen.add((f[3], f[4]["id"]))
                out.append(f)
        return ids, out

    def emit(c, scope, rec, shop):
        p = c["pair"]
        rs = p["request_short"]
        ids, found = match_rows(shop, rec)
        base = {"scope": scope, "group": p["group"], "shop": p["shop"], "request": rs, "missing_fact": FACT[rs][0], "candidate_source": c["source"],
                "candidate_title": rec["title"], "candidate_url": rec["url"], "candidate_id": rec["id"], "candidate_brand": brand_of(rec),
                "candidate_ean": short_ids(ids["ean"]), "candidate_codes": short_ids(ids["code"])}
        if not found:
            rows.append({**base, "match_type": "none", "matched_shop": "", "matched_title": "", "matched_url": "", "matched_id": "", "matched_brand": "", "same_brand": "",
                         "matched_via": "", "page_states_fact": "", "field": "", "quote": "", "quote_found_in_record": "", "reading": ""})
        for kind, k, src_here, s2, r2, src2 in found:
            hits = probe(r2, rs)
            b1, b2 = fold(brand_of(rec)), fold(brand_of(r2))
            read = READ.get((rs, p["shop"], r2["id"]))
            if hits:
                name, q = hits[0]
                state = (read[0] if read else "UNREAD")
                note = read[1] if read else ""
                if len(hits) > 1:
                    note += f" [{len(hits)} probe hits, first one shown; others: " + " || ".join(f"{n}: {t[:90]}" for n, t in hits[1:4]) + "]"
            else:
                name, q, state, note = "", "", "no", "none of the probe words occur anywhere on the matched page" + (". " + read[1] if read else "")
            rows.append({**base, "match_type": kind, "matched_shop": s2, "matched_title": r2["title"], "matched_url": r2["url"], "matched_id": r2["id"],
                         "matched_brand": brand_of(r2), "same_brand": "yes" if b1 and b2 and (b1 in b2 or b2 in b1) else "no" if b1 and b2 else "unknown",
                         "matched_via": f"{k}: {src_here} here / {src2} there", "page_states_fact": state, "field": name, "quote": q,
                         "quote_found_in_record": ("yes" if quote_in_record(r2, q) else "NO") if q else "", "reading": note})
        per_cand.append((scope, c, bool(found)))

    for c in cands:
        emit(c, "protocol candidate" if c["pair"]["group"] == "decline_no_known_fit" else "answered product", c["rec"], c["pair"]["shop"])
    # information only: hits beyond the first 3 that have a match (not part of the count)
    for p in pool:
        if p["group"] != "decline_no_known_fit":
            continue
        hs = DF.hits_for(recs[p["shop"]], flt[p["request_id"]])
        for i, (r, _, rank) in enumerate(hs[3:], 4):
            if match_rows(p["shop"], r)[1]:
                emit({"pair": p, "source": f"filter hit {i} of {len(hs)} (rank {rank}); beyond the protocol's 3"}, "information only (beyond first 3)", r, p["shop"])

    with (OUT / "matches.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    # counts, protocol scope only
    proto = [r for r in rows if r["scope"] in ("protocol candidate", "answered product")]
    matched = [r for r in proto if r["match_type"] != "none"]
    pairs = {(p["shop"], p["request_id"]): p for p in pool}
    key = lambda r: (r["shop"], r["request"])
    pair_keys = {(p["shop"], p["request_short"]) for p in pool}
    cand_n = Counter(key(r) for r in proto if r["match_type"] == "none") + Counter(key(r) for r in matched)
    n_cand = sum(1 for _, c, _ in per_cand if _ in ("protocol candidate", "answered product")) if False else sum(1 for s, c, m in per_cand if s in ("protocol candidate", "answered product"))
    cand_with_match = sum(1 for s, c, m in per_cand if s in ("protocol candidate", "answered product") and m)
    pairs_match = {key(r) for r in matched}
    pairs_fact = {key(r) for r in matched if r["page_states_fact"] == "yes"}
    unread = [r for r in rows if r["page_states_fact"] == "UNREAD"]
    by_group = lambda s: Counter(p["group"] for p in pool if (p["shop"], p["request_short"]) in s)
    cand_ids = Counter()
    for s, c, m in per_cand:
        if s in ("protocol candidate", "answered product"):
            ids = ids_of(c["rec"], c["pair"]["shop"])
            cand_ids["with an EAN"] += bool(ids["ean"])
            cand_ids["with a manufacturer code"] += bool(ids["code"])
            cand_ids["with neither"] += not (ids["ean"] or ids["code"])
    shop_ids = {}
    for s in SHOPS:
        e = sum(1 for r in recs[s] if ids_of(r, s)["ean"])
        c_ = sum(1 for r in recs[s] if ids_of(r, s)["code"])
        shop_ids[s] = (len(recs[s]), e, c_)
    multi = {k: sum(1 for v in index[k].values() if len({s for s, _, _ in v}) > 1) for k in index}
    info = [r for r in rows if r["scope"].startswith("information")]
    summary = {"pairs": len(pool), "candidates": n_cand, "candidates_with_match": cand_with_match, "pairs_with_a_match": len(pairs_match),
               "pairs_with_fact_on_another_shop": len(pairs_fact), "unread": len(unread), "info_rows": len(info)}
    print(summary)
    import itertools
    shared_pairs = Counter()
    for v in index["code"].values():
        for a, b in itertools.combinations(sorted({s for s, _, _ in v}), 2):
            shared_pairs[(a, b)] += 1
    write_md(rows, proto, matched, info, pool, summary, cand_ids, shop_ids, multi, pairs_match, pairs_fact, by_group, recs, dict(shared_pairs))


def write_md(rows, proto, matched, info, pool, S, cand_ids, shop_ids, multi, pairs_match, pairs_fact, by_group, recs, shared_pairs):
    g = Counter(p["group"] for p in pool)
    L = ["# Repair feasibility, local part: EAN and manufacturer-code matching\n",
         "No API call, no live page, no model. `analysis/repair_local_match.py`; every row in `matches.csv` (one row per candidate and matched page, plus one row per candidate with no match).\n",
         "## Result\n",
         f"**Pairs with at least one candidate whose missing fact is stated on another shop's page: {S['pairs_with_fact_on_another_shop']} of {S['pairs']}** "
         f"(declines {len([1 for _ in pairs_fact if True and any(p['group']=='decline_no_known_fit' and (p['shop'], p['request_short']) == _ for p in pool)])} of {g['decline_no_known_fit']}; "
         f"answered {len([1 for _ in pairs_fact if any(p['group']=='unverifiable_answer' and (p['shop'], p['request_short']) == _ for p in pool)])} of {g['unverifiable_answer']}). "
         f"The go/no-go of the repair arm needs at least 6 pairs, not counting the answered ones.\n",
         "| | count |", "|---|---|",
         f"| pairs in the frozen repair pool | {S['pairs']} ({g['decline_no_known_fit']} declines + {g['unverifiable_answer']} unverifiable answers) |",
         f"| candidates taken (declines: first 3 filter hits in the filter's order; answers: the named product) | {S['candidates']} |",
         f"| candidates that carry an EAN / a manufacturer code / neither | {cand_ids['with an EAN']} / {cand_ids['with a manufacturer code']} / {cand_ids['with neither']} |",
         f"| candidates with a match in another shop (EAN, then code) | {S['candidates_with_match']} |",
         f"| pairs with at least one matched candidate | {S['pairs_with_a_match']} |",
         f"| pairs where a matched page states the missing fact | {S['pairs_with_fact_on_another_shop']} |", ""]
    L += ["## Matched candidates (protocol scope)\n"]
    if not matched:
        L.append("None.\n")
    for r in matched:
        L += [f"### {r['shop']} · request `{r['request']}` · {r['candidate_source']}",
              f"- Missing fact: {r['missing_fact']}",
              f"- Candidate: {r['candidate_title']} ({r['candidate_url']}); brand {r['candidate_brand'] or '-'}; EAN {r['candidate_ean'] or '-'}; codes {r['candidate_codes'] or '-'}",
              f"- Matched by {r['match_type']}: {r['matched_via']} → **{r['matched_shop']}**: {r['matched_title']} ({r['matched_url']}); brand {r['matched_brand'] or '-'}; same brand: {r['same_brand']}",
              f"- Page states the fact: **{r['page_states_fact']}**" + (f"; {r['field']}: “{r['quote']}”" if r['quote'] else ""),
              f"- Reading: {r['reading']}", ""]
    L += ["## Why the count is this low\n",
          "Matching itself works: across the eight catalogues " + f"{multi['ean']} EANs and {multi['code']} manufacturer codes occur in at least two shops. "
          "But the candidates in the pool are almost all products that no other shop in the set lists. Records carrying each identifier, per shop:\n",
          "| shop | records | with an EAN | with a manufacturer code |", "|---|---|---|---|"]
    L += [f"| {s} | {n} | {e} | {c} |" for s, (n, e, c) in shop_ids.items()]
    L += ["", "Four shops carry an EAN (Bagno di Stile, Inbagno, Jo-Bagno for 74 records, OBI); Iperceramica has neither an EAN nor a code. The two shared EANs are Inbagno–OBI. "
          "The codes shared by two or more shops are, by shop pair: " + ", ".join(f"{a}–{b} {n}" for (a, b), n in shared_pairs.items()) + ".\n",
          f"## Beyond the protocol's 3 candidates (information only, not counted)\n",
          f"Matching every filter hit of the 42 declines (2,429 hits) instead of the first 3 finds matched candidates for {len({(r['shop'], r['request']) for r in info})} further pairs (Inbagno `1d5e` and Inbagno `ad1c`; Inbagno `1d5e` also has the one protocol match above); "
          f"rows in `matches.csv` with scope `information only`: {S['info_rows']}.\n"]
    for r in info:
        L.append(f"- {r['shop']} `{r['request']}` · {r['candidate_source']}: {r['candidate_title'][:70]} ↔ {r['matched_shop']}: {r['matched_title'][:70]} ({r['match_type']}; same brand: {r['same_brand']}); page states the fact: {r['page_states_fact']}" + (f"; {r['field']}: “{r['quote'][:160]}”" if r['quote'] else "") + (f"; {r['reading'][:420]}" if r['reading'] and 'none of the probe' not in r['reading'] else ""))
    L += ["", "## How to read the columns\n",
          "- `page_states_fact`: `no` = none of the keyword probe's words occur anywhere on the matched page; `yes` = I read the probe hit and the quote states the fact for that exact product; `partial` = a probe hit that states something close to the fact or only part of the rules (the reading says what); only `yes` is counted. "
          "`UNREAD` would mean a hit not yet read.",
          "- `quote_found_in_record`: the quote was checked as an exact substring (whitespace-normalised) of the saved record of the matched page.",
          "- `same_brand`: brand strings of both records, compared loosely; `unknown` when one side has no brand field. Inbagno's `brand` field holds the shop's own name, so `no` there does not mean a collision (the matched Deghi pages are Geberit products and the code is Geberit's).",
          "- Candidates come from the frozen filter, which over-includes: its first 3 hits are often not the product the buyer asked for. I did not re-rank them (protocol: the filter's order).",
          "- Identifier rules are in the script's docstring. A shop's own article number is not used as a manufacturer code."]
    (OUT / "matches.md").write_text("\n".join(L) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
