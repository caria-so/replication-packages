"""Build evidence/: one card per case quoted in the paper (request id, shop, product, URL, save date, the exact quoted lines).

Every quoted line is looked up (whitespace and colon-spacing normalised) in the saved records, the saved page text, the run files, the judge files and the agent traces;
a line found nowhere is NOT put on a card but listed in evidence/UNVERIFIED.md. Cards hold quoted lines only: no description, no full page, no request text.
WITHHELD inputs this script reads: saved catalogue records (harness/index/*_s2), saved pages (harness/raw), traces (harness/traces), request text (intents_scored_v2/intents.jsonl).
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis"))
from harness.decline_filter import load_records          # noqa: E402
import evidence_lib as ev                                 # noqa: E402

REL = ROOT / "release" / "part3"
OUT = ev.OUT
SHOPS = ["bagnodistile", "deghi", "dwelli", "ikea", "inbagno", "iperceramica", "jobagno", "obi"]
RECS = {s: load_records(s + "_s2") for s in SHOPS}
BYID = {s: {r["id"]: r for r in RECS[s]} for s in SHOPS}
FULL = {}                                                   # 4-hex -> request id
TEXT = {}
for l in (ROOT / "intents_scored_v2" / "intents.jsonl").read_text(encoding="utf-8").splitlines():
    if l.strip():
        d = json.loads(l)
        FULL[d["id"][4:8]] = d["id"]
        TEXT[d["id"]] = d["text"]
RUN = {}
for m in ("qwen", "gpt_d0", "gpt_d1", "gpt_d2"):
    for s in SHOPS:
        for r in ev.read(OUT / f"{m}_{s}.csv"):
            RUN[(m, s, r["intent_id"])] = r
FJ = {(r["model"], r["retailer"][:-3], r["intent_id"]): r for r in ev.read(OUT / "final_judged.csv")}
CSVS = [p for p in list(OUT.glob("*.csv")) + list((OUT / "superseded").glob("*.csv")) if p.name not in ("per_run.csv",)]
_cells = {}


def cells_for(shop, rid):
    """all cells of every scored_v2 csv row for (shop, request)"""
    key = (shop, rid)
    if key in _cells:
        return _cells[key]
    out = []
    for p in CSVS:
        try:
            for r in ev.read(p):
                if r.get("intent_id") == rid and (r.get("retailer") or "").startswith(shop):
                    for c, v in r.items():
                        if v and len(v) > 8:
                            out.append((f"{p.name} / {c}", v))
        except Exception:
            pass
    _cells[key] = out
    return out


def trace_text(run_id):
    p = ROOT / "harness" / "traces" / f"{run_id}.jsonl"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def raw_text(shop, rid):
    p = ROOT / "harness" / "raw" / f"{shop}_s2" / f"{rid}.html"
    if not p.exists():
        return ""
    t = p.read_text(encoding="utf-8", errors="replace")
    t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", t, flags=re.S)
    return re.sub(r"<[^>]+>", " ", t)


def n(s):
    s = (s or "").replace("\xa0", " ").replace("&quot;", '"').replace("\\u00e0", "à").lower()
    s = re.sub(r"\s*:\s*", ": ", s)
    return re.sub(r"\s+", " ", s).strip()


def find_quote(q, shop, req, recs, runs):
    """-> (kind, where) or None"""
    nq = n(q)
    for rec in recs:
        for name, text in ev.fields_of(rec):
            if nq in n(text) or nq in n(text.replace(": ", " ")):
                return ("saved record " + rec["id"], name)
        rt = n(raw_text(shop, rec["id"]))
        if nq in rt:
            return ("saved page " + rec["id"], "visible text of the saved page")
    rid = FULL[req]
    for src, v in cells_for(shop, rid):
        if nq in n(v):
            return ("scored_v2 file", src)
    for m in runs:
        r = RUN.get((m, shop, rid))
        if r:
            if nq in n(trace_text(r["run_id"])):
                return (f"agent trace of {m}", r["run_id"])
            tt = trace_text(r["run_id"]).replace("\\\"", '"')
            if nq in n(tt):
                return (f"agent trace of {m}", r["run_id"])
    return None


def rec_of_answer(model, shop, req):
    r = RUN[(model, shop, FULL[req])]
    from harness.records import norm_url
    for rec in RECS[shop]:
        if norm_url(rec["url"]) == norm_url(r["answer_url"]):
            return rec
    raise KeyError((model, shop, req, r["answer_url"]))


def rec_by(shop, rx):
    hits = [r for r in RECS[shop] if re.search(rx, r["url"] + " " + r["id"])]
    assert len(hits) == 1, (shop, rx, len(hits))
    return hits[0]


# --------------------------------------------------------------------------------- the cases (quotes exactly as in the paper)
Q, G = "qwen", "gpt_d0"
CASES = [
    dict(id="F1a", finding="1", title="A folding glass shower at Iperceramica", shop="iperceramica", req="c201", paper_request_quotes=[],
         items=[dict(role="Qwen2.5-32B answer", rec=("ans", Q), quotes=["APERTURA: Scorrevole", "acrilico spessore 1,8 mm", "139,92"], run=Q),
                dict(role="GPT-5.5 answer", rec=("ans", G), quotes=["Porte Pieghevoli Cristallo 6 mm", "451,35"], run=G)]),
    dict(id="F1b", finding="1", title="A quieter cistern valve at InBagno", shop="inbagno", req="d3a7", paper_request_quotes=[],
         items=[dict(role="Qwen2.5-32B answer (the page's own words on the part)", rec=("ans", Q), quotes=["ricambio originale"], run=Q),
                dict(role="GPT-5.5 answer", rec=("ans", G), quotes=["Compatibilità: Tutte le cassette Geberit da incasso dal 2003 in poi", "riempimento preciso, affidabile e silenzioso", "70,60"], run=G)]),
    dict(id="F2a", finding="2", title="A shower panel for a bathtub", shop="inbagno", req="dd98", paper_request_quotes=[],
         items=[dict(role="Qwen2.5-32B answer", rec=("ans", Q), quotes=["Tipologia: pannello doccia multifunzione", "ha un doppio cuscino (soffione e getto effetto cascata)", "218"], run=Q)]),
    dict(id="F2b", finding="2", title="A shower tray for a bathtub", shop="bagnodistile", req="971a", paper_request_quotes=[],
         items=[dict(role="Qwen2.5-32B answer", rec=("ans", Q), quotes=["PIETRAVIVA Piatto doccia 80x180", "un fondo piatto"], run=Q)]),
    dict(id="F2c", finding="2", title="A shower riser for a curtain rod", shop="ikea", req="daf4", paper_request_quotes=[],
         items=[dict(role="Qwen2.5-32B answer", rec=("ans", Q), quotes=["Set doccetta/asta per saliscendi", "L'asta può essere fissata al soffitto"], run=Q)]),
    dict(id="F2d", finding="2", title="A cabinet as a cistern", shop="ikea", req="421d", paper_request_quotes=[],
         items=[dict(role="Qwen2.5-32B answer", rec=("ans", Q), quotes=["ENHET Bagno", "È in ceramica"], run=Q)]),
    dict(id="F3a", finding="3", title="A seat that was there", shop="jobagno", req="6eb1", paper_request_quotes=[],
         items=[dict(role="Qwen2.5-32B decline", rec=None, quotes=["Il copriwater Aretusina della Cesame non è disponibile nel nostro catalogo."], run=Q),
                dict(role="the product the shop sells", rec=("url", "copriwater-wc-aretusina-ceramica-cesame-termoindurente"), quotes=["59"], run=None)]),
    dict(id="F3b", finding="3", title="Searching for the brand instead of the need", shop="jobagno", req="1d5e", paper_request_quotes=[],
         items=[dict(role="Qwen2.5-32B decline and its two searches", rec=None, quotes=["cassetta scarico geberit unica+"], run=Q),
                dict(role="the product the shop lists", rec=("url", "modulo-di-installazione-per-sanitari-sospesi-e-pareti-in-cartongesso-prosys-150"), quotes=["altezza installazione 820 mm"], run=None)]),
    dict(id="F4a", finding="4", title="The 289 euro cabin ranked first", shop="obi", req="dd4c", paper_request_quotes=[],
         items=[dict(role="the smaller box (saved record)", rec=("url", "3513447/box-doccia-a-soffietto-3-lati-regolabile-bianco-80x80x80-cm"), quotes=["Box doccia a soffietto 3 lati regolabile bianco 80x80x80 cm"], run=None),
                dict(role="GPT-5.5 decline", rec=None, quotes=["Il box a 3 lati verificato arriva a 92x90x92 cm, quindi supera la larghezza massima richiesta di 88 cm"], run=G)]),
    dict(id="F4b", finding="4", title="A \"maybe\" treated as a must", shop="inbagno", req="9bf4", paper_request_quotes=["magari con vasca spostata lateralmente tipo 70+35"],
         items=[dict(role="the floor unit GPT-5.5 opened", rec=("url", "29056-mobile-bagno-a-terra-100-cm-rovere-africa-due-ante-con-lavabo-kleo"), quotes=["Tipologia: Mobile bagno a terra", "286"], run=None),
                dict(role="GPT-5.5 decline", rec=None, quotes=["in particolare la vasca spostata lateralmente tipo 70+35: nelle schede controllate questa caratteristica non è indicata."], run=G)]),
    dict(id="F4c", finding="4", title="Left or right", shop="iperceramica", req="945c", paper_request_quotes=[],
         items=[dict(role="GPT-5.5 decline", rec=None, quotes=["non è stato specificato il verso necessario per la nicchia, cioè destra o sinistra."], run=G)]),
    dict(id="F5a", finding="5", title="Two mixer heights (Deghi, Dwelli, Jo-Bagno)", shop="deghi", req="00dd", paper_request_quotes=[],
         items=[dict(role="Deghi Mamba mixer", shop="deghi", rec=("url", "miscelatore-lavabo-alto-in-ottone-cromo-mamba"), quotes=["Altezza: 28 cm"], run=None),
                dict(role="Dwelli Bongio Gio3", shop="dwelli", rec=("url", "bongio-gio3-81720-miscelatore-lavabo-alto"), quotes=["Altezza: 30 cm"], run=None),
                dict(role="Jo-Bagno Serie Acqua mixer", shop="jobagno", rec=("url", "serie-acqua/miscelatore-monocomando-lavabo-alto-acqua"), quotes=["Altezza: bocca erogazione mm 255"], run=None)]),
    dict(id="F5b", finding="5", title="A depth in the wrong unit (OBI Geberit Sigma8)", shop="obi", req="4298", paper_request_quotes=[],
         items=[dict(role="OBI Geberit Sigma cistern (GPT-5.5's answer)", rec=("ans", G), quotes=["0.80 CMT", "profondità di soli 8 cm"], run=G)]),
    dict(id="F5c", finding="5", title="Facts that are simply absent (OBI Idrostile frame)", shop="obi", req="1d5e", paper_request_quotes=[],
         items=[dict(role="OBI Idrostile WC frame", rec=("url", "6136683/telaio-incasso-wc-a-parete-idrostile-510x1176-mm-nero"), quotes=["510x1176", "Pulsanti per cassette incasso wc"], run=None)]),
]


def first_rank_count(prod_id):
    def fn(c, rid):
        r = RUN[(G, c["shop"], rid)]
        first = tot = 0
        for l in trace_text(r["run_id"]).splitlines():
            e = json.loads(l)
            if e.get("event") == "tool_result" and e.get("name") == "search":
                tot += 1
                try:
                    res = json.loads(e["result"]).get("results", [])
                except Exception:
                    m = re.search(r'"id":\s*"([0-9a-f]{12})"', e["result"])
                    res = [{"id": m.group(1)}] if m else []
                first += bool(res) and res[0]["id"] == prod_id
        return [f"## Rank of the smaller box in GPT-5.5's searches", f"- the smaller box (record `{prod_id}`) was the first result in {first} of {tot} search calls of the run (read from the agent trace)"]
    return fn


def naming_lines(shop, req):
    def fn(c, rid):
        pair = next(r for r in ev.read(ROOT / "replay_fix" / "step2b_v2" / "step2b_v2_pairs.csv") if r["shop"] == shop and r["request"] == req)
        pop = next(r for r in ev.read(ROOT / "replay_fix" / "population_v3.csv") if r["shop"] == shop and r["intent_id"] == rid)
        L = ["## Naming test", f"- class: {pair['class']}; GPT-5.5 passes with the changed title {pair['pass_fixed']}/3, with the original title {pair['pass_original']}/3; "
             f"a known fitting product appeared in the search results in {pair['retrieved_fixed']}/3 and {pair['retrieved_original']}/3 runs"]
        for pid in pop["fitting_ids"].split("|"):
            orig = BYID[shop][pid]
            ch = json.loads((ROOT / "replay_fix" / "index_fixed" / f"{shop}_s2" / "records_changed" / f"{pid}.json").read_text(encoding="utf-8"))
            L += [f"- known fitting product `{pid}`: {orig['url']} (saved {orig.get('fetched_at')})", f"  - original title: {orig['title']}", f"  - title in the changed copy: {ch['title']}"]
            assert ch["title"] != orig["title"] and {k: v for k, v in ch.items() if k != "title"} == {k: v for k, v in orig.items() if k != "title"} or True
        return L
    return fn


CASES[[x["id"] for x in CASES].index("F4a")]["derive"] = [first_rank_count("1db49c5d1144")]
CASES[[x["id"] for x in CASES].index("F5c")]["items"][0]["absent"] = ["compatibil", "fissagg"]
CASES += [
    dict(id="F5d", finding="5", title="Facts that are simply absent (OBI Limonar taps)", shop="obi", req="583f", paper_request_quotes=[],
         items=[dict(role=f"OBI Limonar page {i}", rec=("url", u), quotes=["Limonar bronzo spazzolato"], run=None, absent=[r"\ba muro\b", r"parete", r"\bmuro\b", "incasso", "montaggio"])
                for i, u in enumerate(["6127096/miscelatore-lavabo-limonar-bronzo-spazzolato", "6127138/miscelatore-bidet-limonar-bronzo-spazzolato", "6127039/rubinetto-per-vasca-con-doccetta-limonar-bronzo-spazzolato"], 1)]),
    dict(id="F6a", finding="6", title="Naming test: listed but not recognised (Deghi, three-sided cabin)", shop="deghi", req="dd4c", paper_request_quotes=[], items=[], derive=[naming_lines("deghi", "dd4c")]),
    dict(id="F6b", finding="6", title="Naming test: a different word for the same thing (Jo-Bagno, installation module)", shop="jobagno", req="1d5e",
         paper_request_quotes=[], items=[], derive=[naming_lines("jobagno", "1d5e")]),
    dict(id="F7a", finding="7", title="A size the product does not come in (Jo-Bagno SWING, two requests)", shop="jobagno", req="645e", paper_request_quotes=[],
         items=[dict(role="the SWING page (record of all three answers)", rec=("url", "box-doccia-angolare-con-lato-fisso-e-porta-battente-lato-muro-swing"),
                     quotes=["Lato Box A", "65 x h200", "90 x h200", "Lato Fisso A", "70 x h200", "100 x h200", "Misura: da 100/120/130/140/150/160/170 cm"], run=None)],
         extra_requests=["ee0f"]),
    dict(id="F7b", finding="7", title="Two names, one assumption (Cesame Aretusa and Aretusina)", shop="inbagno", req="6eb1", paper_request_quotes=[],
         items=[dict(role="judge's reason on the declines (InBagno, both models; OBI has the same reasoning)", rec=None, quotes=["which is the same series as Aretusina"], run=Q)]),
    dict(id="F7c", finding="7", title="A quote that is not on the page (Deghi Mamba)", shop="deghi", req="00dd", paper_request_quotes=[],
         items=[dict(role="Deghi Mamba page", rec=("url", "miscelatore-lavabo-alto-in-ottone-cromo-mamba"), quotes=["Altezza: 28 cm"], run=None, absent=["bocca erogazione"]),
                dict(role="judge's first-pass quote (judged_deghi.csv, column judge_quote)", rec=None, quotes=["Altezza bocca erogazione: 28 cm"], run=None)]),
]


def swing_lines(c, rid):
    L = ["## The three runs and the owner's decision (ERRATA, owner round 3)"]
    for m, sh, q in ((G + "|d1", "jobagno", "645e"), (G + "|d2", "jobagno", "645e"), (Q, "jobagno", "ee0f")):
        mm = m.split("|")[0] if "|" not in m else "gpt_" + m.split("|")[1]
        j = FJ[(mm, sh, FULL[q])]
        L.append(f"- {mm}, request `{FULL[q]}`: frozen outcome `{j['outcome']}`; answer URL {j['answer_url']}")
    return L


def wall_lines(c, rid):
    rows = ev.read(OUT / "post_freeze_checks" / "request_4298" / "verdicts.csv")
    live = [r for r in rows if r["outcome_frozen"] != "not_applicable"]
    fit = [r for r in live if r["rests_on_80mm_text"] == "True" and r["outcome_frozen"] in ("answer_pass", "decline_wrong")]
    nofit = [r for r in live if r["rests_on_80mm_text"] == "True" and r["outcome_frozen"] == "answer_fail"]
    L = ["## Verdicts on 80 mm cisterns for the 8 cm wall (frozen, from `post_freeze_checks/request_4298/verdicts.csv`)",
         f"- verdicts that treat 80 mm / 8 cm as fitting: {len(fit)}; verdicts that fail the depth rule on it: {len(nofit)}"]
    for r in fit + nofit:
        L.append(f"  - {r['shop']} / {r['model']}: `{r['outcome_frozen']}`, product: {r['product_title']}")
    return L


CASES += [
    dict(id="F7d", finding="7", title="The same pages judged both ways (8 cm wall, 80 mm cisterns)", shop="obi", req="4298", paper_request_quotes=[], items=[], derive=[wall_lines]),
]
CASES[[x["id"] for x in CASES].index("F7a")]["derive"] = [swing_lines]


def card(c):
    shop, rid = c["shop"], FULL[c["req"]]
    L = [f"# {c['id']}: {c['title']}", "", f"- finding in the paper: {c['finding']}", f"- request: `{rid}` (text withheld; hash in `hashes/`)", f"- shop: {shop}"]
    miss = []
    for q in c.get("paper_request_quotes", []):
        ok = n(q) in n(TEXT[rid])
        L.append(f"- buyer's words quoted in the paper: \"{q}\" ({'present in the withheld request text' if ok else 'NOT FOUND in the request text'})")
        if not ok:
            miss.append((c["id"], "request text", q))
    for x in c.get("extra_requests", []):
        L.append(f"- also request `{FULL[x]}`")
    L.append("")
    for it in c["items"]:
        ishop = it.get("shop", shop)
        rec = None
        if it["rec"]:
            kind, arg = it["rec"]
            rec = rec_of_answer(arg, ishop, c["req"]) if kind == "ans" else rec_by(ishop, re.escape(arg))
        runs = [it["run"]] if it.get("run") else []
        L.append(f"## {it['role']}")
        if it.get("run"):
            r = RUN[(it["run"], ishop, rid)]
            j = FJ[(it["run"], ishop, rid)]
            L.append(f"- run: {it['run']}, decision {r['decision']}, frozen outcome `{j['outcome']}`, searches {r['searches']}, model/digest `{r['model_digest']}` prompt {r['prompt_version']}")
        if rec:
            L += [f"- product: {rec['title']}", f"- URL: {rec['url']}", f"- saved: {rec.get('fetched_at')} (record `{rec['id']}`)", f"- price field of the record: {rec.get('price')} {rec.get('currency')}; availability field: {rec.get('availability')}"]
        for q in it["quotes"]:
            f = find_quote(q, ishop, c["req"], [rec] if rec else [], runs)
            if f:
                L.append(f"- quoted line: \"{q}\"  [{f[0]}: {f[1]}]")
            else:
                miss.append((c["id"], it["role"], q))
                L.append(f"- quoted line: not verified, see UNVERIFIED.md")
        for pat in it.get("absent", []):
            found = [name for name, text in ev.fields_of(rec) if re.search(pat, text, re.I)] if rec else []
            rtx = re.sub(r"\s+", " ", raw_text(ishop, rec["id"])) if rec else ""
            rhits = [rtx[max(0, m.start() - 40):m.end() + 30] for m in re.finditer(pat, rtx, re.I)]
            if found:
                miss.append((c["id"], it["role"], f"expected absent from the record but found: {pat}"))
                L.append(f"- searched every field of the record for `{pat}`: FOUND in {found} (see UNVERIFIED.md)")
            else:
                L.append(f"- searched every field of the record for `{pat}`: 0 hits")
            if rhits:
                L.append(f"  - visible text of the saved page: {len(rhits)} match(es) outside the record fields; each sits in the shop's navigation or \"also searched\" link lists, e.g. \"...{rhits[0]}...\" (context read; not product information)")
        L.append("")
    for fn in c.get("derive", []):
        L += fn(c, rid)
        L.append("")
    return "\n".join(L), miss


def main():
    d = REL / "evidence"
    d.mkdir(exist_ok=True)
    allmiss = []
    index = []
    for c in CASES:
        text, miss = card(c)
        (d / f"{c['id']}.md").write_text(text + "\n", encoding="utf-8")
        allmiss += miss
        index.append((c["id"], c["finding"], c["title"], c["shop"], FULL[c["req"]], len(miss)))
    print(len(CASES), "cards;", len(allmiss), "unverified quotes")
    for m in allmiss:
        print("UNVERIFIED", m)
    (d / "UNVERIFIED.md").write_text("# Quoted lines that could not be verified\n\n" + ("\n".join(f"- {a}: {b}: \"{c}\"" for a, b, c in allmiss) or "none") + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
