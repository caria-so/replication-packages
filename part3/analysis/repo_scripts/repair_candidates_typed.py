"""Of the 42 frozen-basis repair declines: pairs with at least one candidate (first 3 filter hits, filter's order) that carries an EAN or a manufacturer code
AND whose title matches the key's product_type. No API call, no live page, no model.

Identifier rules: as in repair_local_match.py (EAN: gtin / EAN(s); manufacturer code: mpn, Codice* rows, Jo-Bagno sku).
Title match (script, no judgement): the content words of the key's product_type (folded, words of >= 4 letters, minus the stop words below) are each found as a
5-letter stem in the folded title. `lenient` = only the first content word (the head noun) is found. The strict reading is the count asked for; lenient is a sensitivity.

python analysis/repair_candidates_typed.py   ->  results/scored_v2/page_repair_checks/candidates_typed.md / .csv
"""
from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import repair_local_match as M          # noqa: E402

ev, DF, fold = M.ev, M.DF, M.fold
STOP = {"con", "per", "della", "delle", "degli", "dello", "dalla", "nella", "sono", "senza", "tipo"}


# Hand-read corrections of the script's title match, (shop, request, candidate no) -> (matches?, why). The script stays the primary count; these show what a reading changes.
READ = {
    ("deghi", "d0b2", 1): (True, "lavabo da incasso: the shop's word for it; whether it is sottopiano is the missing fact itself"),
    ("deghi", "d0b2", 2): (True, "same"), ("deghi", "d0b2", 3): (True, "same"),
    ("inbagno", "1d5e", 1): (True, "a built-in cistern for a suspended WC; the title says 'cassetta ad incasso' without 'di scarico'"),
    ("inbagno", "1d5e", 3): (True, "a built-in cistern; title omits 'di scarico'"),
    ("obi", "b5e0", 2): (True, "a single roller for a shower enclosure"),
    ("obi", "971a", 3): (False, "a front panel for a bathtub, not a bathtub"),
    ("inbagno", "ad1c", 2): (False, "a set of lavabo, bidet and shower mixers, not a shower mixer"),
}
BORDERLINE = {("deghi", "8fe8", 2): "set with a wall-mounted ('a muro') lavabo mixer plus bidet and shower parts",
              ("deghi", "8fe8", 3): "same"}


def words(pt: str) -> list:
    return [w for w in re.findall(r"[a-z]{4,}", fold(pt)) if w not in STOP]


def stems_in(title: str, ws: list):
    """Whole words (a plural or a different last letter allowed), found IN THE ORDER of the product_type: 'miscelatore doccia incasso' is not 'miscelatore ... incasso doccia'."""
    t, pos, out = fold(title), 0, []
    for w in ws:
        m = re.compile(r"\b" + re.escape(w[:-1] if len(w) > 5 else w) + r"\w*").search(t, pos)
        out.append(bool(m))
        if m:
            pos = m.end()
    return out


def main() -> None:
    D = ev.Data()
    DF.require_filters()
    flt = DF.load_filters()
    recs, _ = M.load_all()
    pool = [p for p in ev.read(M.OUT / "repair_pool_frozen.csv") if p["group"] == "decline_no_known_fit"]
    assert len(pool) == 42
    rows = []
    for p in pool:
        pt = D.keys[p["request_id"]]["product_type"]
        ws = words(pt)
        hs = DF.hits_for(recs[p["shop"]], flt[p["request_id"]])
        assert len(hs) == int(p["n_filter_hits"])
        for i, (r, _, rank) in enumerate(hs[:3], 1):
            ids = M.ids_of(r, p["shop"])
            ok = stems_in(r["title"], ws)
            rows.append({"shop": p["shop"], "request": p["request_short"], "product_type": pt, "candidate_no": i, "title": r["title"], "url": r["url"],
                         "ean": "; ".join(ids["ean"]), "codes": "; ".join(ids["code"]), "has_id": bool(ids["ean"] or ids["code"]),
                         "type_words": " ".join(ws), "title_matches_strict": bool(ws) and all(ok), "title_matches_lenient": bool(ws) and ok[0],
                         "title_matches_read": READ.get((p["shop"], p["request_short"], i), (bool(ws) and all(ok), ""))[0], "read_note": READ.get((p["shop"], p["request_short"], i), (0, BORDERLINE.get((p["shop"], p["request_short"], i), "")))[1]})
    out = M.OUT / "candidates_typed.csv"
    with out.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    pairs = lambda f: sorted({(r["shop"], r["request"]) for r in rows if f(r)})
    P = {"candidates": len(rows), "with_id": sum(r["has_id"] for r in rows), "type_strict": sum(r["title_matches_strict"] for r in rows),
         "both_strict": pairs(lambda r: r["has_id"] and r["title_matches_strict"]), "both_lenient": pairs(lambda r: r["has_id"] and r["title_matches_lenient"]),
         "both_read": pairs(lambda r: r["has_id"] and r["title_matches_read"]), "borderline": pairs(lambda r: r["has_id"] and r["read_note"] and (r["shop"], r["request"], r["candidate_no"]) in {(a, b, c) for a, b, c in BORDERLINE}),
         "id_only": pairs(lambda r: r["has_id"]), "type_only": pairs(lambda r: r["title_matches_strict"])}
    L = ["# Repair declines with a coded candidate of the right product type\n",
         "No API call. `analysis/repair_candidates_typed.py`; rows in `candidates_typed.csv`. The 42 declines of the frozen repair pool; candidates = first 3 hits of the frozen filter, in its order "
         "(as in `matches.md`). Coded = has an EAN or a manufacturer code (rules in `repair_local_match.py`). Type match = every content word of the key's `product_type` is found (whole word, in order) in the candidate's title.\n",
         f"## Count: **{len(P['both_strict'])} of 42 pairs** have at least one candidate that is coded and whose title matches the product type (script rule)\n",
         f"After my reading of the titles (`title_matches_read`; the corrections are listed at the end): **{len(P['both_read'])} of 42**. Borderline, not counted: {len([x for x in P['borderline'] if x not in P['both_read']])} more (Deghi `8fe8`: a set with a wall-mounted lavabo mixer).\n",
         f"Sensitivity, lenient type match (only the head noun, the first content word, must be in the title): {len(P['both_lenient'])} of 42. "
         f"For reference: pairs with a coded candidate of any type {len(P['id_only'])}; pairs with a type-matching candidate with or without a code {len(P['type_only'])}. "
         f"Candidates: {P['candidates']}, of which coded {P['with_id']}, type-matching (strict) {P['type_strict']}.\n",
         "## The pairs (after reading; `+read` = not matched by the script, added by my reading)\n", "| shop | request | product_type | qualifying candidates (title; EAN / code) |", "|---|---|---|---|"]
    for s, q in P["both_read"]:
        q_rows = [r for r in rows if (r["shop"], r["request"]) == (s, q) and r["has_id"] and r["title_matches_read"]]
        L.append(f"| {s} | `{q}` {'' if (s, q) in P['both_strict'] else '+read'} | {q_rows[0]['product_type']} | " + "<br>".join(f"#{r['candidate_no']} {r['title'][:80]} ({r['ean'] or '-'} / {r['codes'] or '-'})" for r in q_rows) + " |")
    extra = [x for x in P["both_lenient"] if x not in P["both_strict"]]
    if extra:
        L += ["", "## Added by the lenient reading only\n", "| shop | request | product_type | candidate |", "|---|---|---|---|"]
        for s, q in extra:
            for r in rows:
                if (r["shop"], r["request"]) == (s, q) and r["has_id"] and r["title_matches_lenient"] and not r["title_matches_strict"]:
                    L.append(f"| {s} | `{q}` | {r['product_type']} | #{r['candidate_no']} {r['title'][:80]} |")
    L += ["", "## My corrections to the script's title match\n", "| shop | request | candidate | read as | why |", "|---|---|---|---|---|"]
    for (sh, q, n), (v, why) in READ.items():
        t = next(r["title"] for r in rows if (r["shop"], r["request"], r["candidate_no"]) == (sh, q, n))
        L.append(f"| {sh} | `{q}` | #{n} {t[:70]} | {'type matches' if v else 'not the type'} | {why} |")
    for (sh, q, n), why in BORDERLINE.items():
        t = next(r["title"] for r in rows if (r["shop"], r["request"], r["candidate_no"]) == (sh, q, n))
        L.append(f"| {sh} | `{q}` | #{n} {t[:70]} | borderline, not counted | {why} |")
    (M.OUT / "candidates_typed.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print({k: (len(v) if isinstance(v, list) else v) for k, v in P.items()})


if __name__ == "__main__":
    main()
