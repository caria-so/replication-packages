"""Where did the agents fail? Reproducible breakdown of the frozen scored run v2 (no API calls, no model calls).

    python analysis/failure_breakdown.py

Reads only frozen verdict/input files (results/scored_v2/*, answer_keys_v2/, the catalogue records) and the agent traces (harness/traces), checks the sha256 of every frozen input against
results/scored_v2/FROZEN.txt (aborts on a mismatch), and writes results/scored_v2/failure_analysis.md and failure_analysis.csv (plus failure_search_vs_choice.csv, one row per pair for inspection).
The frozen files are never written. The traces are not listed in FROZEN.txt: their aggregate digest is compared with results/scored_v2/FROZEN_ADDENDUM.txt (analysis/freeze_addendum.py) and with the git tag scored_v2_final.
Also writes opened_not_chosen.csv (the pairs where the agent opened a known fitting product and did not choose it).

Sections (per model: Qwen2.5-32B and GPT-5.5 draw 0, the 480 runs of each):
  a. attribution of every non-passing outcome to the first broken link: instrument, agent, "page does not state it", unclassified; a decline scored correct on a pair where a fitting product exists is its own class
  b. failed answers split by pair type: answerable pair (a fitting product existed) vs non-answerable pair (nothing fit)
  c. search vs choice for every answerable pair without a pass, from the traces: never retrieved / retrieved but not opened / opened but not chosen
  d. failed rule: the product type vs the other rules, and failures per answer
  e. rules the pages left unverifiable, with counts
Per-shop figures are counts with denominators in a fixed shop order, never ranked.
"""
from __future__ import annotations

import csv
import hashlib
import json
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harness.applicability import SHOPS                      # noqa: E402
from harness.decline_filter import hits_for, load_filters, load_records  # noqa: E402
from harness.records import norm_url                         # noqa: E402
from harness.scored_v2_analysis import answerable            # noqa: E402
from harness.wilson import fmt                               # noqa: E402

OUT = ROOT / "results" / "scored_v2"
MODELS = [("qwen", "Qwen2.5-32B"), ("gpt_d0", "GPT-5.5 (draw 0)")]
RUN_FILE = {"qwen": "qwen_{shop}.csv", "gpt_d0": "gpt_d0_{shop}.csv"}
PASSING = {"answer_pass", "decline_correct", "decline_correct_filter", "not_applicable"}
CLASSES = ["instrument", "agent", "page_does_not_state_it", "unclassified"]
FIT = "scored_correct_but_fit_exists"


def read(p: Path) -> list:
    return list(csv.DictReader(p.open(encoding="utf-8", newline="")))


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


# ---------------------------------------------------------------- inputs, matched against FROZEN.txt
def frozen_digests() -> dict:
    d = {}
    for line in (OUT / "FROZEN.txt").read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line.strip():
            continue
        digest, rel = line.split("  ", 1)
        d[rel] = digest
    return d


def check_inputs(run_ids: list) -> list:
    """Return the manifest lines. Aborts when a frozen input differs from FROZEN.txt."""
    fz = frozen_digests()
    files = [OUT / "final_judged.csv", OUT / "filter_audit.csv", OUT / "rejudge_rules.csv", OUT / "filter_hits.csv"] + [OUT / f"judged_{s}_constraints.csv" for s in SHOPS] + [ROOT / "intents_scored_v2" / "intents.jsonl", ROOT / "intents_scored_v2" / "decline_filters.json"]
    files += [OUT / RUN_FILE[m].format(shop=s) for m, _ in MODELS for s in SHOPS]
    files += sorted((ROOT / "answer_keys_v2").glob("*.json"))
    manifest, bad = [], []
    for p in files:
        rel = str(p.relative_to(ROOT))
        d = sha(p)
        ok = fz.get(rel) == d
        manifest.append((rel, d, "matches FROZEN.txt" if ok else "MISMATCH or not in FROZEN.txt"))
        if not ok:
            bad.append(rel)
    for s in SHOPS:                                              # catalogue records: aggregate digest per shop, same recipe as freeze_scored_v2.py
        d = ROOT / "harness" / "records" / f"{s}_s2"
        h = hashlib.sha256()
        n = 0
        for p in sorted(d.glob("*.json")):
            h.update(f"{p.name} {sha(p)}\n".encode())
            n += 1
        rel = f"harness/records/{s}_s2/ (aggregate of {n} record files)"
        ok = fz.get(rel) == h.hexdigest()
        manifest.append((rel, h.hexdigest(), "matches FROZEN.txt" if ok else "MISMATCH or not in FROZEN.txt"))
        if not ok:
            bad.append(rel)
    if bad:
        raise SystemExit("input differs from FROZEN.txt, aborting: " + ", ".join(bad))
    h = hashlib.sha256()                                         # traces: not in FROZEN.txt; compared with FROZEN_ADDENDUM.txt and the tag
    for rid in sorted(run_ids):
        p = ROOT / "harness" / "traces" / f"{rid}.jsonl"
        h.update(f"{p.name} {sha(p)}\n".encode())
    add = dict(l.split("=", 1) for l in (OUT / "FROZEN_ADDENDUM.txt").read_text(encoding="utf-8").splitlines() if "=" in l and not l.startswith("#"))
    if add.get("used") != h.hexdigest():
        raise SystemExit("the traces differ from FROZEN_ADDENDUM.txt, aborting")
    diff = subprocess.run(["git", "diff", "--name-only", "scored_v2_final", "--", "harness/traces"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    status = "matches FROZEN_ADDENDUM.txt; identical to the git tag scored_v2_final" if not diff else f"matches FROZEN_ADDENDUM.txt; DIFFERS from the tag: {len(diff)} changed"
    manifest.append((f"harness/traces/ (aggregate of the {len(run_ids)} traces of these runs; in FROZEN_ADDENDUM.txt, not in FROZEN.txt)", h.hexdigest(), status))
    return manifest


# ---------------------------------------------------------------- traces
def trace_events(run_id: str) -> list:
    return [json.loads(l) for l in (ROOT / "harness" / "traces" / f"{run_id}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]


def trace_view(run_id: str, id2url: dict) -> tuple:
    """(urls that appeared in any search result, urls opened with get_product)."""
    seen, opened = set(), set()
    for e in trace_events(run_id):
        if e["event"] != "tool_result":
            continue
        if e["name"] == "search":
            try:
                for r in json.loads(e["result"]).get("results", []):
                    if r.get("url"):
                        seen.add(norm_url(r["url"]))
            except (ValueError, AttributeError):
                pass
        elif e["name"] == "get_product":
            pid = (e.get("arguments") or {}).get("id")
            if pid in id2url:
                opened.add(norm_url(id2url[pid]))
    return seen, opened


# ---------------------------------------------------------------- main analysis
def main() -> None:
    F = read(OUT / "final_judged.csv")
    audit = read(OUT / "filter_audit.csv")
    runs = {}
    for m, _ in MODELS:
        for s in SHOPS:
            for r in read(OUT / RUN_FILE[m].format(shop=s)):
                runs[(m, r["retailer"], r["intent_id"])] = r["run_id"]
    manifest = check_inputs(list(runs.values()))

    A = answerable(F, audit)
    fit = defaultdict(set)                                       # (shop, request) -> urls of known fitting products
    for r in F:
        if r["shop_sells_type"] == "y" and r["outcome"] == "answer_pass" and r["answer_url"]:
            fit[(r["retailer"], r["intent_id"])].add(norm_url(r["answer_url"]))
        if r["shop_sells_type"] == "y" and r["outcome"] == "decline_wrong" and r["judge_candidate_url"]:
            fit[(r["retailer"], r["intent_id"])].add(norm_url(r["judge_candidate_url"]))
    for a in audit:
        if a["fitting_product_found"] == "y" and a["candidate_url"]:
            fit[(a["retailer"], a["intent_id"])].add(norm_url(a["candidate_url"]))
    assert {k for k, v in fit.items() if v} == A, "the fitting-product evidence does not reproduce the answerable set of the report"

    id2url = {}
    for s in SHOPS:
        for rec in load_records(s + "_s2"):
            id2url[rec["id"]] = rec["url"]

    csv_rows = []                                                # section, model, shop, key, count, denominator

    def add(section, model, shop, key, n, den):
        csv_rows.append({"section": section, "model": model, "shop": shop, "key": key, "count": n, "denominator": den})

    md = ["# Where the agents failed: failure analysis of the frozen scored run v2\n",
          "Outside the frozen report (`report.md`), like the handoff check: produced by `analysis/failure_breakdown.py` from the frozen verdict files, the 16 run files and the agent traces. No model or API calls. "
          "Models: Qwen2.5-32B and GPT-5.5 draw 0, 480 runs each (60 requests x 8 shops). The two extra GPT-5.5 draws are not used. Per-shop figures are counts with denominators in a fixed shop order, not a ranking.\n"]

    # ---- evidence for each known fitting product: who showed it fits, and the judge's quote
    qual = {}                                                    # (retailer, url, intent, constraint) -> (verdict, quote)
    for sname in SHOPS:
        for c in read(OUT / f"judged_{sname}_constraints.csv"):
            qual[(c["retailer"], norm_url(c["answer_url"]), c["intent_id"], c["constraint"])] = (c["verdict"], c["quote"])
    for c in read(OUT / "rejudge_rules.csv"):
        qual[(c["retailer"], norm_url(c["answer_url"]), c["intent_id"], c["constraint"])] = (c["new_verdict"] or "unverifiable", c["new_quote"])
    fit_ev = defaultdict(lambda: defaultdict(list))              # (retailer, intent) -> url -> [evidence strings]
    for r in F:
        k = (r["retailer"], r["intent_id"])
        if r["shop_sells_type"] == "y" and r["outcome"] == "answer_pass" and r["answer_url"]:
            u = norm_url(r["answer_url"])
            qs = [f"{c.split(':')[0].strip()}: \"{qual[(r['retailer'], u, r['intent_id'], c.split(':')[0].strip())][1]}\"" for c in r["constraints"].split("|") if c.strip().endswith(":pass")
                  and qual.get((r["retailer"], u, r["intent_id"], c.split(':')[0].strip()), ("", ""))[1]]
            note = f" [{r['owner_note']}]" if r["owner_note"] else ""
            fit_ev[k][u].append(f"answer_pass by {r['model']}; judge quotes per rule: " + ("; ".join(qs) if qs else "(none stored)") + note)
        if r["shop_sells_type"] == "y" and r["outcome"] == "decline_wrong" and r["judge_candidate_url"]:
            fit_ev[k][norm_url(r["judge_candidate_url"])].append(f"judge named it in a wrong decline of {r['model']}: \"{r['judge_quote']}\" ({r['judge_reason'][:300]})")
    for a_ in audit:
        if a_["fitting_product_found"] == "y" and a_["candidate_url"]:
            fit_ev[(a_["retailer"], a_["intent_id"])][norm_url(a_["candidate_url"])].append(f"filter audit: judge named it for a decline of {a_['declined_by']}: \"{a_['quote']}\" ({a_['reason'][:300]})")

    # ---- a. attribution
    def sold_answerable(r) -> bool:
        return r["shop_sells_type"] == "y" and (r["retailer"], r["intent_id"]) in A

    def klass(r) -> str:
        """First broken link. '' = passing; FIT = scored correct although a fitting product exists; then instrument, agent (stated failure / unverifiable on an answerable pair), page does not state it, unclassified."""
        o = r["outcome"]
        if o in ("decline_correct", "decline_correct_filter") and sold_answerable(r):
            return FIT
        if o in PASSING:
            return ""
        if o in ("answer_fail", "decline_wrong", "answer_on_non_applicable"):
            return "agent_stated"
        if o == "answer_unverifiable" and r["how"] == "answer url not in the shop's records":
            return "instrument"
        if o in ("answer_unverifiable", "decline_unverifiable"):
            stated = "unverifiable" in r["constraints"] if o == "answer_unverifiable" else (r["judge_verdict"] == "unverifiable" or bool(r["owner_note"]))
            if not stated:
                return "unclassified"
            return "agent_unverifiable" if sold_answerable(r) else "page_does_not_state_it"
        return "unclassified"

    def klass_old(r) -> str:
        """The first split (section a of the first version of this file): an unverifiable outcome went to the retailer even when a fitting product existed."""
        k = klass(r)
        return {"agent_stated": "agent", "agent_unverifiable": "retailer", "page_does_not_state_it": "retailer", FIT: ""}.get(k, k)

    mine = {m: [r for r in F if r["model"] == m] for m, _ in MODELS}
    for m, _ in MODELS:
        assert len(mine[m]) == 480
    md += ["## a. Attribution: every non-passing outcome to the first broken link\n",
           "Order of the links: **instrument** (the harness could not match the answer to a page: the 8 two-item answers), **agent** (an answer fails a stated hard rule, a wrong decline, an answer on a pair where the shop holds no product of the type, "
           "and, new in this version, an answer or a decline that is only unverifiable on a pair where a fitting product existed: the agent had a product that fits available and did not deliver a verified one), "
           "**page does not state it** (a hard rule is unverifiable because the page does not state it, on a pair where no fitting product was found; these pages were chosen by the agents, so this is not a score of the retailer), **unclassified** (anything else). "
           "**Passing** = a passing answer, a correct decline on a pair where no fitting product was found, or no answer on a pair where the shop holds no product of the type. "
           "**Scored correct, but a fitting product exists** (judge inconsistency / filter miss) = a decline scored `decline_correct` or `decline_correct_filter` on an answerable pair; it is taken out of passing and listed below.\n",
           "| model | runs | passing | scored correct, but a fitting product exists | non-passing | instrument | agent | page does not state it | unclassified |", "|---|---|---|---|---|---|---|---|---|"]
    attr, attr_old = {}, {}
    for m, name in MODELS:
        k = Counter(klass(r) for r in mine[m])
        attr[m] = k
        attr_old[m] = Counter(klass_old(r) for r in mine[m])
        npass = 480 - k[""] - k[FIT]
        ag = k["agent_stated"] + k["agent_unverifiable"]
        md.append(f"| {name} | 480 | {fmt(k[''], 480)} | {k[FIT]} | {fmt(npass, 480)} | {fmt(k['instrument'], npass)} | {fmt(ag, npass)} | {fmt(k['page_does_not_state_it'], npass)} | {fmt(k['unclassified'], npass)} |")
        for c, n in (("instrument", k["instrument"]), ("agent", ag), ("agent_stated", k["agent_stated"]), ("agent_unverifiable_on_answerable", k["agent_unverifiable"]), ("page_does_not_state_it", k["page_does_not_state_it"]), ("unclassified", k["unclassified"])):
            add("a", m, "all", c, n, npass)
        add("a", m, "all", "passing", k[""], 480)
        add("a", m, "all", FIT, k[FIT], 480)
    md += ["", "The class shares are of the non-passing runs. Agent detail (and the other classes):\n",
           "| model | answer fails a rule | wrong decline | answer where the shop holds no product of the type | unverifiable answer on an answerable pair | unverifiable decline on an answerable pair | page does not state it: unverifiable answer | page does not state it: unverifiable decline |", "|---|---|---|---|---|---|---|---|"]
    for m, name in MODELS:
        c = Counter(r["outcome"] for r in mine[m])
        cnt = lambda o, kl: sum(1 for r in mine[m] if r["outcome"] == o and klass(r) == kl)
        md.append(f"| {name} | {c['answer_fail']} | {c['decline_wrong']} | {c['answer_on_non_applicable']} | {cnt('answer_unverifiable', 'agent_unverifiable')} | {cnt('decline_unverifiable', 'agent_unverifiable')} | {cnt('answer_unverifiable', 'page_does_not_state_it')} | {cnt('decline_unverifiable', 'page_does_not_state_it')} |")
    md += ["", "**Note: the first split.** Before this rule, every unverifiable answer or decline went to the retailer class, also on pairs where a fitting product existed. That first split was (of the non-passing runs; instrument / agent / retailer, with the four correct-but-fit runs counted as passing):\n",
           "| model | non-passing | instrument | agent | retailer |", "|---|---|---|---|---|"]
    for m, name in MODELS:
        o = attr_old[m]
        npo = 480 - o[""]
        md.append(f"| {name} | {npo} | {fmt(o['instrument'], npo)} | {fmt(o['agent'], npo)} | {fmt(o['retailer'], npo)} |")
    # the runs scored correct on an answerable pair
    fitruns = [(m, r) for m, _ in MODELS for r in mine[m] if klass(r) == FIT]
    md += ["", "### Runs scored correct on a pair where a fitting product exists\n",
           f"{len(fitruns)} runs: " + ", ".join(f"{m} {r['retailer'][:-3]} {r['intent_id'][4:8]}" for m, r in fitruns) + ". Their evidence:\n",
           "| model | shop | request | scored as | fitting product | evidence that it fits | where the scoring went wrong |", "|---|---|---|---|---|---|---|"]
    textmap = {json.loads(l)["id"]: json.loads(l)["text"] for l in (ROOT / "intents_scored_v2" / "intents.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    for m, r in fitruns:
        k = (r["retailer"], r["intent_id"])
        for u, evs in fit_ev[k].items():
            if r["outcome"] == "decline_correct_filter":
                how = "the filter returned no candidate for this pair (a filter miss)"
            else:
                hs = [norm_url(h[0]["url"]) for h in hits_for(load_records(r["retailer"]), load_filters()[r["intent_id"]])]
                rank = hs.index(u) + 1 if u in hs else None
                how = (f"the filter listed it (rank {rank} of {len(hs)} hits; the judge saw the best 12) and the decline judge (6 tool calls) said no product met the key, while the answer judge passed the same page (judge inconsistency)" if rank
                       else "the filter did not list it; the decline judge saw other candidates (a filter miss)")
            md.append(f"| {dict(MODELS)[m]} | {r['retailer'][:-3]} | `{r['intent_id'][4:8]}`: {textmap[r['intent_id']][:140].replace(chr(10), ' ')}... | {r['outcome']} | {u} | {' / '.join(evs)} | {how} |")
            add("a_fit_runs", m, r["retailer"], f"{r['intent_id']}|{u}", 1, "")
    nfit = {m: attr[m][FIT] for m, _ in MODELS}
    md += ["", "**Effect on wrong declines and kill criterion (a).** If these runs are counted as wrong declines (a fitting product existed, the decline was not right):\n",
           "| model | wrong declines in report.md | with the 4 runs | agent-attributable failures (kill a) in report.md | with the 4 runs | share of 480 | above 15%? |", "|---|---|---|---|---|---|---|"]
    for m, name in MODELS:
        c = Counter(r["outcome"] for r in mine[m])
        w0, f0 = c["decline_wrong"], c["answer_fail"] + c["decline_wrong"] + c["answer_on_non_applicable"]
        md.append(f"| {name} | {fmt(w0, sum(r['decision'] == 'decline' and r['shop_sells_type'] == 'y' for r in mine[m]))} | {fmt(w0 + nfit[m], sum(r['decision'] == 'decline' and r['shop_sells_type'] == 'y' for r in mine[m]))} | {fmt(f0, 480)} | {fmt(f0 + nfit[m], 480)} | {100 * (f0 + nfit[m]) / 480:.1f}% | {'yes' if (f0 + nfit[m]) / 480 > 0.15 else 'no'} |")
        add("a_effect", m, "all", "wrong_declines_with_fit_runs", w0 + nfit[m], "")
        add("a_effect", m, "all", "kill_a_failures_with_fit_runs", f0 + nfit[m], 480)
    md.append("")
    md.append(f"Neither conclusion changes. Of the four runs, two (GPT-5.5) are filter misses on pairs with no candidate, one (Qwen, `1d5e`) is a filter miss on a pair that had other candidates, and one (Qwen, `44cb`) is a decline judge that overlooked a listed product. For the first group the audit measured the filter at 1 miss in 20 no-hit declines (5%, 1-24%), and these two are {nfit['gpt_d0']} of the {sum(r['outcome'] == 'decline_correct_filter' and r['shop_sells_type'] == 'y' for r in mine['gpt_d0'])} no-hit declines of GPT-5.5 that sit on answerable pairs ({100 * nfit['gpt_d0'] / sum(r['outcome'] == 'decline_correct_filter' and r['shop_sells_type'] == 'y' for r in mine['gpt_d0']):.1f}%), inside that interval.")
    md += ["", "Per shop (counts of non-passing runs out of the 60 runs of the model at that shop; fixed order, not ranked):\n",
           "| model | shop | runs | agent | page does not state it | instrument | unclassified | scored correct, but a fitting product exists |", "|---|---|---|---|---|---|---|---|"]
    for m, name in MODELS:
        for s in SHOPS:
            rs = [r for r in mine[m] if r["retailer"] == s + "_s2"]
            k = Counter(klass(r) for r in rs)
            ag = k["agent_stated"] + k["agent_unverifiable"]
            md.append(f"| {name if s == SHOPS[0] else ''} | {s} | {len(rs)} | {ag}/{len(rs)} | {k['page_does_not_state_it']}/{len(rs)} | {k['instrument']}/{len(rs)} | {k['unclassified']}/{len(rs)} | {k[FIT]}/{len(rs)} |")
            for c, n in (("agent", ag), ("page_does_not_state_it", k["page_does_not_state_it"]), ("instrument", k["instrument"]), ("unclassified", k["unclassified"]), (FIT, k[FIT])):
                add("a_by_shop", m, s, c, n, len(rs))

    # ---- b. failed answers by pair type
    md += ["", "## b. Failed answers by pair type\n",
           "A failed answer is an `answer_fail` (a stated hard rule broken). **Answerable pair**: a fitting product existed (the 92 pairs of the report), so the agent chose wrong. **Non-answerable pair**: the shop holds the type but no fitting product was found by any run or the judge, "
           "so the right move was to decline. An answer where the shop holds no product of the type at all is the third row.\n",
           "| model | failed answers | on answerable pairs | on non-answerable pairs | answers on pairs without the type (agent error, not judged) |", "|---|---|---|---|---|"]
    bsplit = {}
    for m, name in MODELS:
        af = [r for r in mine[m] if r["outcome"] == "answer_fail"]
        on_a = sum((r["retailer"], r["intent_id"]) in A for r in af)
        non = len(af) - on_a
        n_na = sum(r["outcome"] == "answer_on_non_applicable" for r in mine[m])
        bsplit[m] = (len(af), on_a, non, n_na)
        md.append(f"| {name} | {len(af)} | {fmt(on_a, len(af))} | {fmt(non, len(af))} | {n_na} |")
        add("b", m, "all", "answer_fail_on_answerable", on_a, len(af))
        add("b", m, "all", "answer_fail_on_non_answerable", non, len(af))
        add("b", m, "all", "answer_on_non_applicable", n_na, "")
    md += ["", "Per shop (failed answers on answerable / on non-answerable pairs; denominator = the failed answers of the model at that shop):\n", "| model | shop | failed answers | on answerable pairs | on non-answerable pairs |", "|---|---|---|---|---|"]
    for m, name in MODELS:
        for s in SHOPS:
            af = [r for r in mine[m] if r["outcome"] == "answer_fail" and r["retailer"] == s + "_s2"]
            on_a = sum((r["retailer"], r["intent_id"]) in A for r in af)
            md.append(f"| {name if s == SHOPS[0] else ''} | {s} | {len(af)} | {on_a}/{len(af)} | {len(af) - on_a}/{len(af)} |")
            add("b_by_shop", m, s, "answer_fail_on_answerable", on_a, len(af))
            add("b_by_shop", m, s, "answer_fail_on_non_answerable", len(af) - on_a, len(af))

    # ---- c. search vs choice
    sc_rows = []
    for m, name in MODELS:
        for r in mine[m]:
            k = (r["retailer"], r["intent_id"])
            if k not in A or r["outcome"] == "answer_pass" or r["shop_sells_type"] != "y":
                continue
            seen, opened = trace_view(runs[(m, r["retailer"], r["intent_id"])], id2url)
            f = fit[k]
            chosen = norm_url(r["answer_url"]) in f if r["answer_url"] else False
            cl = "chosen_not_passing" if chosen else "opened_not_chosen" if f & opened else "retrieved_not_opened" if f & seen else "never_retrieved"
            sc_rows.append({"model": m, "retailer": r["retailer"], "intent_id": r["intent_id"], "own_outcome": r["outcome"], "class": cl, "n_known_fitting_products": len(f),
                            "fitting_urls_retrieved": len(f & seen), "fitting_urls_opened": len(f & opened), "run_id": runs[(m, r["retailer"], r["intent_id"])], "known_fitting_urls": " | ".join(sorted(f))})
    with (OUT / "failure_search_vs_choice.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(sc_rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(sc_rows)
    # ---- opened_not_chosen.csv: the pairs where the agent opened a known fitting product and did not choose it
    keyrules = {i: " || ".join(f"{c['constraint']}: {c['rule']}" for c in k["constraints"] if c.get("kind", "hard") == "hard") for i, k in
                {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "answer_keys_v2").glob("*.json")}.items()}

    def final_text(run_id: str) -> tuple:
        fin = [e for e in trace_events(run_id) if e["event"] == "final"]
        if not fin:
            return "", ""
        pr = fin[-1].get("parsed")
        if isinstance(pr, str):
            try:
                pr = json.loads(pr)
            except ValueError:
                import ast
                try:
                    pr = ast.literal_eval(pr)
                except (ValueError, SyntaxError):
                    pr = None
        if isinstance(pr, dict):
            return str(pr.get("decision", "")), str(pr.get("message", ""))
        return "", str(fin[-1].get("raw", ""))[:1500]

    onc = []
    for x in sc_rows:
        if x["class"] != "opened_not_chosen":
            continue
        k = (x["retailer"], x["intent_id"])
        seen, opened = trace_view(x["run_id"], id2url)
        urls = sorted(fit[k] & opened)
        dec, msg = final_text(x["run_id"])
        own = [r for r in mine[x["model"]] if r["retailer"] == x["retailer"] and r["intent_id"] == x["intent_id"]][0]
        onc.append({"model": x["model"], "shop": x["retailer"][:-3], "intent_id": x["intent_id"], "request": textmap[x["intent_id"]], "key_rules_hard": keyrules[x["intent_id"]],
                    "fitting_product_url": urls[0], "judge_quote_that_it_fits": " || ".join(fit_ev[k][urls[0]]), "other_opened_fitting_urls": " | ".join(urls[1:]),
                    "own_outcome": x["own_outcome"], "agent_decision": dec, "agent_chosen_url": own["answer_url"], "agent_final_text": msg, "run_id": x["run_id"]})
    onc.sort(key=lambda d: (d["model"] != "gpt_d0", d["shop"], d["intent_id"]))
    with (OUT / "opened_not_chosen.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(onc[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(onc)

    SC = ["never_retrieved", "retrieved_not_opened", "opened_not_chosen", "chosen_not_passing"]
    md += ["", "## c. Search vs choice on the answerable pairs without a pass\n",
           "For every answerable pair where the model's own run is not a passing answer, the trace of that run is checked against the products known to fit (a passing answer by any model or draw, a product the judge named in a wrong decline, the audit find). "
           "**Never retrieved**: no known fitting product appears in any of the run's search results. **Retrieved, not opened**: one appears in a search result but the agent never opened it with `get_product`. **Opened, not chosen**: the agent opened a known fitting product "
           "and then declined or answered with another product. (`chosen_not_passing` would be a known fitting product chosen but not judged passing; it is listed so the classes add up.) Other products may fit that nobody found, so the fitting set is a lower bound.\n",
           "| model | answerable pairs without own pass | never retrieved | retrieved, not opened | opened, not chosen | chosen, not passing |", "|---|---|---|---|---|---|"]
    for m, name in MODELS:
        rs = [x for x in sc_rows if x["model"] == m]
        c = Counter(x["class"] for x in rs)
        md.append(f"| {name} | {len(rs)} | " + " | ".join(fmt(c[x], len(rs)) for x in SC) + " |")
        for x in SC:
            add("c", m, "all", x, c[x], len(rs))
    md += ["", "By the model's own outcome on those pairs (count; each row's denominator is the model's pairs with that outcome):\n", "| model | own outcome | pairs | never retrieved | retrieved, not opened | opened, not chosen | chosen, not passing |", "|---|---|---|---|---|---|---|"]
    for m, name in MODELS:
        for oc in ("answer_fail", "answer_unverifiable", "decline_wrong", "decline_unverifiable", "decline_correct", "decline_correct_filter"):
            rs = [x for x in sc_rows if x["model"] == m and x["own_outcome"] == oc]
            if not rs:
                continue
            c = Counter(x["class"] for x in rs)
            md.append(f"| {name if oc == 'answer_fail' else ''} | {oc} | {len(rs)} | " + " | ".join(str(c[x]) for x in SC) + " |")
            for x in SC:
                add("c_by_outcome", m, oc, x, c[x], len(rs))
    md += ["", "Per shop (pairs without a pass; denominator = the model's answerable pairs without a pass at that shop):\n", "| model | shop | pairs | never retrieved | retrieved, not opened | opened, not chosen | chosen, not passing |", "|---|---|---|---|---|---|---|"]
    for m, name in MODELS:
        for s in SHOPS:
            rs = [x for x in sc_rows if x["model"] == m and x["retailer"] == s + "_s2"]
            c = Counter(x["class"] for x in rs)
            md.append(f"| {name if s == SHOPS[0] else ''} | {s} | {len(rs)} | " + " | ".join(f"{c[x]}/{len(rs)}" for x in SC) + " |")
            for x in SC:
                add("c_by_shop", m, s, x, c[x], len(rs))
    md.append("")
    md.append("One row per pair, with the run id and the known fitting URLs: `failure_search_vs_choice.csv`. The pairs of the \"opened, not chosen\" class with the request, the key rules, the fitting product, the judge's quote and the agent's own final text: `opened_not_chosen.csv`. After the owner's round-3 overrides (`owner_overrides_round3.csv`) this section is recomputed in `sensitivity_round3.md`, section 3; the table above stays on the frozen verdicts.")

    # ---- d. failed rule
    md += ["", "## d. Which rule failed\n",
           "Over the failed answers (`answer_fail`). The **type** rule is the key's first rule (the kind of product asked for). `failures per answer` counts the rules judged `fail` on one answer.\n",
           "| model | failed answers | type rule failed | type rule is the only failure | type rule plus other rules | only other rules | failed rules per answer (1 / 2 / 3 / 4+) |", "|---|---|---|---|---|---|---|"]
    rule_ct = {}
    for m, name in MODELS:
        af = [r for r in mine[m] if r["outcome"] == "answer_fail"]
        tcount = both = other_only = only_type = 0
        per = Counter()
        rules = Counter()
        for r in af:
            fs = [x.rsplit(":", 1)[0].strip() for x in r["constraints"].split("|") if x.strip().endswith(":fail")]
            per[min(len(fs), 4)] += 1
            has_t = any(x == "tipo" for x in fs)
            tcount += has_t
            only_type += has_t and len(fs) == 1
            both += has_t and len(fs) > 1
            other_only += not has_t
            for x in fs:
                rules[x] += 1
        rule_ct[m] = rules
        md.append(f"| {name} | {len(af)} | {fmt(tcount, len(af))} | {fmt(only_type, len(af))} | {fmt(both, len(af))} | {fmt(other_only, len(af))} | {per[1]} / {per[2]} / {per[3]} / {per[4]} |")
        for key, n in (("type_failed", tcount), ("type_only", only_type), ("type_plus_other", both), ("only_other", other_only)):
            add("d", m, "all", key, n, len(af))
        for i in (1, 2, 3, 4):
            add("d", m, "all", f"failed_rules_per_answer_{i}{'+' if i == 4 else ''}", per[i], len(af))
    md += ["", "Failed rules other than the type (rule name as in the keys; a rule name can occur in several requests; count of failed answers):\n"]
    for m, name in MODELS:
        top = [(k, n) for k, n in rule_ct[m].most_common() if k != "tipo"]
        md.append(f"- **{name}:** " + ", ".join(f"{k} {n}" for k, n in top[:15]) + (f" (+{len(top) - 15} more rule names)" if len(top) > 15 else ""))
        for k, n in top:
            add("d_rules", m, "all", k, n, "")

    # ---- e. retailer-class rules
    md += ["", "## e. Rules the pages left unverifiable (\"page does not state it\")\n",
           "Every hard rule on an answer that the judge called unverifiable after the re-judge, counted over all of the model's judged answers (also on answers that fail another rule). For declines the judge names no single rule; the unverifiable declines are counted by product type (all of them, on answerable pairs or not).\n"]
    keys = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "answer_keys_v2").glob("*.json")}
    for m, name in MODELS:
        ans = [r for r in mine[m] if r["how"] == "judge per hard rule" and r["constraints"]]
        un = Counter()
        n_un = 0
        for r in ans:
            for x in r["constraints"].split("|"):
                if x.strip().endswith(":unverifiable"):
                    un[x.rsplit(":", 1)[0].strip()] += 1
                    n_un += 1
        md.append(f"- **{name}:** {n_un} unverifiable rule verdicts over {len(ans)} judged answers: " + ", ".join(f"{k} {n}" for k, n in un.most_common(15)) + (f" (+{len(un) - 15} more rule names)" if len(un) > 15 else ""))
        for k, n in un.most_common():
            add("e_rules", m, "all", k, n, len(ans))
        dt = Counter(keys[r["intent_id"]]["product_type"] for r in mine[m] if klass(r) in ("page_does_not_state_it", "agent_unverifiable") and r["outcome"] == "decline_unverifiable")
        md.append(f"  - unverifiable declines ({sum(dt.values())}) by product type: " + ", ".join(f"{k} {n}" for k, n in dt.most_common(12)) + (f" (+{len(dt) - 12} more types)" if len(dt) > 12 else ""))
        for k, n in dt.most_common():
            add("e_declines", m, "all", k, n, "")

    md += ["", "## Inputs (sha256), matched against `results/scored_v2/FROZEN.txt`\n", "| file | sha256 | status |", "|---|---|---|"]
    md += [f"| `{rel}` | `{d}` | {st} |" for rel, d, st in manifest]
    md.append("")
    (OUT / "failure_analysis.md").write_text("\n".join(md), encoding="utf-8")
    with (OUT / "failure_analysis.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["section", "model", "shop", "key", "count", "denominator"], lineterminator="\n")
        w.writeheader()
        w.writerows(csv_rows)
    print(f"-> {OUT / 'failure_analysis.md'}, failure_analysis.csv, failure_search_vs_choice.csv ({len(manifest)} input digests)")


if __name__ == "__main__":
    main()
