"""Analysis of the scored run v2 on top of the judged files (no model calls). Used by harness/scored_v2_report.py.

Answerable pair: a (shop, request) pair where the shop sells the type and ANY evidence shows a fitting product: a run (any model, any draw) with `answer_pass`, a `decline_wrong` with a
product the judge named, or the filter-audit finding. Task success of a model on a shop = answerable pairs on which that model's own run is `answer_pass` / answerable pairs.
The answerable set is a lower bound of the truly answerable pairs (the evidence is what was found: filter misses on the no-hit declines), so the success rates are upper bounds.
"""
from __future__ import annotations

import csv
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

from harness.applicability import SHOPS
from harness.wilson import fmt, wilson

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results" / "scored_v2"
MODELS = [("qwen", "Qwen2.5-32B"), ("gpt_d0", "GPT-5.5 (draw 0)")]
STRUCTURED = ["ikea", "deghi", "inbagno", "obi", "jobagno"]
PROSE = ["iperceramica", "dwelli", "bagnodistile"]
AUDIT_RATE = (0.01, 0.05, 0.24)       # audited 1/20 and its Wilson interval 1-24%
RIGHT = ("answer_pass", "decline_correct", "decline_correct_filter")


def _gamma_q(a: float, x: float) -> float:
    """Regularised upper incomplete gamma Q(a, x) (series / continued fraction), for the chi-square p-value."""
    if x <= 0:
        return 1.0
    gln = math.lgamma(a)
    if x < a + 1:
        ap, s, d = a, 1 / a, 1 / a
        for _ in range(500):
            ap += 1
            d *= x / ap
            s += d
            if abs(d) < abs(s) * 1e-12:
                break
        return 1 - s * math.exp(-x + a * math.log(x) - gln)
    b, c, d = x + 1 - a, 1e300, 1 / (x + 1 - a)
    h = d
    for i in range(1, 500):
        an = -i * (i - a)
        b += 2
        d = an * d + b
        d = 1e-300 if abs(d) < 1e-300 else d
        c = b + an / c
        c = 1e-300 if abs(c) < 1e-300 else c
        d = 1 / d
        delta = d * c
        h *= delta
        if abs(delta - 1) < 1e-12:
            break
    return math.exp(-x + a * math.log(x) - gln) * h


def chi2_p(counts: list) -> tuple:
    """Homogeneity of k binomials [(successes, n), ...] -> (chi2, df, p)."""
    k, n = sum(c[0] for c in counts), sum(c[1] for c in counts)
    p = k / n
    chi = sum((s - m * p) ** 2 / (m * p * (1 - p)) for s, m in counts if m) if 0 < p < 1 else 0.0
    df = len(counts) - 1
    return chi, df, _gamma_q(df / 2, chi / 2)


def two_prop_p(k1: int, n1: int, k2: int, n2: int) -> float:
    p = (k1 + k2) / (n1 + n2)
    se = math.sqrt(p * (1 - p) * (1 / n1 + 1 / n2))
    z = (k1 / n1 - k2 / n2) / se if se else 0.0
    return math.erfc(abs(z) / math.sqrt(2))


def read(p: Path) -> list:
    return list(csv.DictReader(p.open(encoding="utf-8", newline="")))


def answerable(R: list, audit: list) -> set:
    A = set()
    for r in R:
        if r["shop_sells_type"] != "y":
            continue
        k = (r["retailer"], r["intent_id"])
        if r["outcome"] == "answer_pass" or (r["outcome"] == "decline_wrong" and r["judge_candidate_url"]):
            A.add(k)
    A |= {(a["retailer"], a["intent_id"]) for a in audit if a["fitting_product_found"] == "y"}
    return A


def headline(R: list, audit: list) -> str:
    A = answerable(R, audit)
    ypairs = {(r["retailer"], r["intent_id"]) for r in R if r["shop_sells_type"] == "y"}
    sh = lambda ret: ret.removesuffix("_s2")
    by_ev = {"answer_pass": {k for r in R for k in [(r["retailer"], r["intent_id"])] if r["outcome"] == "answer_pass" and r["shop_sells_type"] == "y"},
             "decline_wrong": {(r["retailer"], r["intent_id"]) for r in R if r["outcome"] == "decline_wrong" and r["judge_candidate_url"] and r["shop_sells_type"] == "y"},
             "audit": {(a["retailer"], a["intent_id"]) for a in audit if a["fitting_product_found"] == "y"}}
    # evidence that does not come from the model's own runs: another model's pass, a judge-named product (decline_wrong with a candidate) or the audit finding
    passes = defaultdict(set)
    for r in R:
        if r["shop_sells_type"] == "y" and r["outcome"] == "answer_pass":
            passes[(r["retailer"], r["intent_id"])].add("qwen" if r["model"] == "qwen" else "gpt")
    judge_named = by_ev["decline_wrong"] | by_ev["audit"]
    ext = lambda k, m: bool(judge_named & {k}) or bool(passes[k] - {"qwen" if m == "qwen" else "gpt"})
    L = ["### 1. Headline: task success on answerable pairs\n",
         f"**Answerable pairs:** {len(A)} of the {len(ypairs)} pairs where the shop sells the type. A pair is answerable when any evidence shows a fitting product: "
         f"an `answer_pass` by any model or draw ({len(by_ev['answer_pass'])} pairs), a `decline_wrong` with a product the judge named ({len(by_ev['decline_wrong'])} pairs, "
         f"{len(by_ev['decline_wrong'] - by_ev['answer_pass'])} of them not already covered by a pass), or the audit finding ({len(by_ev['audit'] - by_ev['answer_pass'] - by_ev['decline_wrong'])} new pair). "
         "**Task success** = pairs where the model's own run is `answer_pass` / answerable pairs. The answerable set is only what the evidence found (filter misses on the no-hit declines), "
         "so it is a lower bound of the truly answerable pairs and the success rates are upper bounds.\n",
         "**Robustness column:** the same rate on the answerable pairs whose evidence does **not** come from the model's own runs (another model's `answer_pass`, a judge-named product, or the audit finding), "
         "so a model cannot define the pairs it is scored on. GPT draws 0-2 count as GPT's own runs.\n",
         "| model | shop | answerable pairs | **TASK SUCCESS** (fitting product found / answerable) | robustness: answerable pairs with evidence not from the model's own runs | robustness: task success on them | secondary: right outcome (answer pass or correct decline) of all pairs |",
         "|---|---|---|---|---|---|---|"]
    for m, name in MODELS:
        for shop in SHOPS + ["ALL 8 SHOPS"]:
            ys = {(r["retailer"], r["intent_id"]): r for r in R if r["model"] == m and r["shop_sells_type"] == "y" and (shop == "ALL 8 SHOPS" or sh(r["retailer"]) == shop)}
            a = [k for k in ys if k in A]
            ok = sum(ys[k]["outcome"] == "answer_pass" for k in a)
            right = sum(r["outcome"] in RIGHT for r in ys.values())
            ae = [k for k in a if ext(k, m)]
            oke = sum(ys[k]["outcome"] == "answer_pass" for k in ae)
            L.append(f"| {name if shop == SHOPS[0] else ''} | {shop} | {len(a)} | **{fmt(ok, len(a))}** | {len(ae)} | **{fmt(oke, len(ae))}** | {fmt(right, len(ys))} |")
    base = len(ypairs - A)
    L += ["", f"**Why \"right outcome\" is secondary:** it rewards declining. A model that declined every pair would score {fmt(base, len(ypairs))} on it "
          f"(the pairs with no known fitting product) and 0 on task success; every correct decline counts as a success there, whether or not the model searched.\n"]
    return "\n".join(L)


def retailer_measure(R: list) -> str:
    """Unverifiable judgments / all judged units, pooled over Qwen and GPT draw 0. Units: one verdict per (shop, page, rule) of the answers and one per (shop, request) of the judged declines."""
    L = ["### 3. Retailer measure: unverifiable judgments per shop (pooled over both models)\n",
         "> **Caveat: this is not a shop comparison.** The answer-rule units cover only the pages the agents chose to answer with, so the measure is selection-biased toward low unverifiable rates "
         "(an agent answers with a page that states its facts; pages that state little are not chosen, and shops where agents rarely answer contribute few units). "
         "Shops differ in how many units each contributes (74 to 178) and in which request types the agents answered. Read the numbers as a property of the judged sample, not of the retailer's catalogue.\n",
         "Units judged: every hard-rule verdict on the pages the two models (Qwen, GPT draw 0) answered with (one per shop, page and rule) plus every judged hit-decline (one per shop and request). "
         "`unverifiable` = the judge found the fact stated neither way.\n",
         "| shop | structure | answer-rule verdicts | judged declines | units | unverifiable | unverifiable rate |", "|---|---|---|---|---|---|---|"]
    cons = {}
    for s in SHOPS:
        for c in read(OUT / f"judged_{s}_constraints.csv"):
            cons[(c["retailer"], c["answer_url"], c["intent_id"], c["constraint"])] = c["verdict"]
    if (OUT / "rejudge_rules.csv").exists():                           # unverifiable rules re-judged with judge_v2_2
        for c in read(OUT / "rejudge_rules.csv"):
            cons[(c["retailer"], c["answer_url"], c["intent_id"], c["constraint"])] = c["new_verdict"] or "unverifiable"
    per = {}
    for s in SHOPS:
        ret = s + "_s2"
        pages = {(r["retailer"], r["answer_url"], r["intent_id"]) for r in R if r["retailer"] == ret and r["model"] in ("qwen", "gpt_d0") and r["decision"] == "answer"
                 and r["shop_sells_type"] == "y" and r["how"] == "judge per hard rule"}
        rule_v = [v for k, v in cons.items() if (k[0], k[1], k[2]) in pages]
        dec = {}
        for r in R:
            if r["retailer"] == ret and r["model"] in ("qwen", "gpt_d0") and r["how"] == "judge with filter hits":
                dec[r["intent_id"]] = r["judge_verdict"]
        dv = list(dec.values())
        un = sum(v == "unverifiable" for v in rule_v) + sum(v == "unverifiable" for v in dv)
        n = len(rule_v) + len(dv)
        per[s] = (un, n)
        L.append(f"| {s} | {'structured' if s in STRUCTURED else 'prose'} | {len(rule_v)} | {len(dv)} | {n} | {un} | {fmt(un, n)} |")
    chi, df, p = chi2_p([per[s] for s in SHOPS])
    L.append("")
    g = {}
    for name, grp in (("structured (IKEA, Deghi, InBagno, OBI, Jo-Bagno)", STRUCTURED), ("prose (Iperceramica, Dwelli, Bagnodistile)", PROSE)):
        g[name] = (sum(per[s][0] for s in grp), sum(per[s][1] for s in grp))
        L.append(f"- **{name}:** {fmt(*g[name])} unverifiable")
    (k1, n1), (k2, n2) = g.values()
    L += [f"- difference prose minus structured: {100 * (k2 / n2 - k1 / n1):+.1f} points, two-proportion z-test p = {two_prop_p(k1, n1, k2, n2):.3g}",
          f"- heterogeneity across the 8 shops: chi-square {chi:.1f}, df {df}, p = {p:.3g}\n"]
    return "\n".join(L), per, g, (chi, df, p), two_prop_p(k1, n1, k2, n2)


def filter_adjustment(R: list) -> str:
    L = ["### 4. Filter adjustment: the audited 5% applied to the no-hit declines\n",
         "The audit found a fitting product in 1 of 20 no-hit declines (5%, Wilson 1–24%). Applied to every no-hit decline (`decline_correct_filter` on pairs the shop sells) this adds expected wrong declines. "
         "The one audit find is itself doubtful (a 140 cm door against a 136–138 cm requirement), so 5% is not a low estimate. Every hit-decline verdict now comes from the 6-call judge, so the observed count is final for the hit-declines and the adjustment covers the no-hit declines only; "
         "the last column adds every `decline_unverifiable` as if wrong, for the other end.\n",
         "| model | declines on pairs the shop sells | no-hit declines (filter) | observed wrong (judge) | + filter misses at 1% / **5%** / 24% | adjusted wrong declines (range) | adjusted share of declines | if every unverifiable were wrong |", "|---|---|---|---|---|---|---|---|"]
    out = {}
    for m, name in MODELS:
        rs = [r for r in R if r["model"] == m and r["shop_sells_type"] == "y" and r["decision"] == "decline"]
        n0 = sum(r["outcome"] == "decline_correct_filter" for r in rs)
        w = sum(r["outcome"] == "decline_wrong" for r in rs)
        u = sum(r["outcome"] == "decline_unverifiable" for r in rs)
        add = [n0 * x for x in AUDIT_RATE]
        lo, mid, hi = (w + a for a in add)
        out[m] = (w, lo, mid, hi)
        L.append(f"| {name} | {len(rs)} | {n0} | {fmt(w, len(rs))} | +{add[0]:.1f} / **+{add[1]:.1f}** / +{add[2]:.1f} | {lo:.0f} – **{mid:.0f}** – {hi:.0f} | "
                 f"{100 * lo / len(rs):.0f}% – **{100 * mid / len(rs):.0f}%** – {100 * hi / len(rs):.0f}% | {w + u} ({100 * (w + u) / len(rs):.0f}%) |")
    L.append("")
    return "\n".join(L), out


def verdict_a(point: float, lo: float, hi: float) -> str:
    """Kill (a) cell: the point estimate decides; the adjusted range is reported in the wording."""
    if point > 0.15:
        return f"**YES** ({100 * point:.0f}% point estimate; above 15% across the whole filter-miss adjustment)" if lo > 0.15 else f"**YES** ({100 * point:.0f}% point estimate)"
    if hi > 0.15:
        return f"no ({100 * point:.0f}% point estimate; reaches {100 * hi:.1f}% only at the upper bound of the filter-miss adjustment)"
    return f"no ({100 * point:.0f}% point estimate; stays below 15% across the filter-miss adjustment)"


def kill_criteria(R: list, A: set, per: dict, g: dict, chi: tuple, p_group: float, adj: dict, sample_keys: list | None = None) -> str:
    L = ["### 5. Kill-criteria check\n",
         "The runbook text was not in the repository, so I used the criteria as worded in the requests and defined each one here; the threshold of (c) is the runbook's, given by the owner (0.7).\n",
         "**(a) Agent-attributable failures above 15%?** Agent-attributable failure = a run whose judged outcome is the agent's error: `answer_fail` (a hard rule violated), `decline_wrong` (a fitting product existed), "
         "`answer_on_non_applicable` (answered for a type the shop does not sell). Not counted: `unverifiable` outcomes (judge or page, not the agent) and declines that were correct. Rates over all 480 runs of the model, "
         "and over the pairs where the shop sells the type.\n",
         "| model | answer_fail | decline_wrong | answer_on_non_applicable | failures / 480 runs | with filter-miss adjustment (5%, 1–24%) | missed opportunities: answerable pairs without an answer_pass | above 15%? |", "|---|---|---|---|---|---|---|---|"]
    for m, name in MODELS:
        rs = [r for r in R if r["model"] == m]
        c = Counter(r["outcome"] for r in rs)
        f = c["answer_fail"] + c["decline_wrong"] + c["answer_on_non_applicable"]
        w, lo, mid, hi = adj[m]
        f_adj = [f - w + x for x in (lo, mid, hi)]
        ys = {(r["retailer"], r["intent_id"]): r for r in rs if r["shop_sells_type"] == "y"}
        a = [k for k in ys if k in A]
        miss = sum(ys[k]["outcome"] != "answer_pass" for k in a)
        L.append(f"| {name} | {c['answer_fail']} | {c['decline_wrong']} | {c['answer_on_non_applicable']} | **{fmt(f, len(rs))}** | {100 * f_adj[0] / len(rs):.0f}% / {100 * f_adj[1] / len(rs):.0f}% / {100 * f_adj[2] / len(rs):.0f}% | "
                 f"{verdict_a(f / len(rs), f_adj[0] / len(rs), f_adj[2] / len(rs))} |")
    ans = {m: Counter(r["outcome"] for r in R if r["model"] == m) for m, _ in MODELS}
    L += ["", "Per answer (how often an answer given is wrong): " + "; ".join(
        f"{name} {fmt(ans[m]['answer_fail'], ans[m]['answer_pass'] + ans[m]['answer_fail'] + ans[m]['answer_unverifiable'])} answers fail a rule" for m, name in MODELS) + ".\n"]
    (k1, n1), (k2, n2) = g.values()
    vals = {s: per[s][0] / per[s][1] for s in SHOPS}
    L += ["**(b) Retailer variance near zero?** Unverifiable rate (descriptive only) per shop (retailer measure above) ranges from "
          f"{100 * min(vals.values()):.0f}% ({min(vals, key=vals.get)}) to {100 * max(vals.values()):.0f}% ({max(vals, key=vals.get)}); heterogeneity chi-square {chi[0]:.1f} on {chi[1]} df, p = {chi[2]:.3g}; "
          f"prose shops {100 * k2 / n2:.0f}% vs structured shops {100 * k1 / n1:.0f}% (p = {p_group:.3g}). "
          + "**Not assessable with this design:** the answer-rule units are selected by the agents (selection-biased toward low unverifiable rates, see the caveat above the retailer table), so the shop-to-shop spread "
          f"(chi-square p = {chi[2]:.3g}) does not measure retailer variance in either direction.\n"]
    if sample_keys:
        marks = {(m["model"], m["retailer"], m["intent_id"]): m for m in read(OUT / "owner_marks.csv")}
        by = {(r["model"], r["retailer"], r["intent_id"]): r for r in R}
        ok = {fld: sum(by[k][fld] == marks[k]["owner_verdict"] for k in sample_keys) for fld in ("outcome_first_pass", "outcome_judge")}
        n = len(sample_keys)
        late = [k for k in sample_keys if by[k]["outcome_judge"] != marks[k]["owner_verdict"] and by[k]["outcome_first_pass"] == marks[k]["owner_verdict"]]
        L += [f"**(c) Judge-human agreement below 0.7?** Runbook threshold: agreement below 0.7 = kill. Agreement of the judge with the owner's marks on the 30 random rows (`owner_marks.csv`): "
              f"**{fmt(ok['outcome_judge'], n)}** with the final judge verdicts (before the owner overrides), {fmt(ok['outcome_first_pass'], n)} with the 2-call first-pass verdicts. "
              f"Verdict: **{'below 0.7: criterion hit' if ok['outcome_judge'] / n < 0.7 else 'not hit'}** (point estimate {ok['outcome_judge'] / n:.2f}; lower Wilson bound {wilson(ok['outcome_judge'], n)[0]:.2f}). "
              + ("Rows where the owner marked the first-pass verdict and a later re-judge changed it (the owner's mark may need to be redone): " + "; ".join(f"{k[0]} {k[1][:-3]} {k[2][4:]}" for k in late) + "." if late else "No random row changed after the owner marked it.") + "\n"]
    return "\n".join(L)


def task_numbers(R: list, audit: list) -> dict:
    A = answerable(R, audit)
    out = {"answerable": len(A)}
    for m, _ in MODELS:
        ys = {(r["retailer"], r["intent_id"]): r for r in R if r["model"] == m and r["shop_sells_type"] == "y"}
        a = [k for k in ys if k in A]
        out[m] = (sum(ys[k]["outcome"] == "answer_pass" for k in a), len(a))
    return out


def pending_effect(R: list, audit: list) -> str:
    """Headline with the owner's two pending rows kept as judged, and flipped to pass."""
    base = task_numbers(R, audit)
    flip = [dict(r) for r in R]
    for r in flip:
        if r["owner_pending"] == "y" and r["decision"] == "answer":
            r["outcome"] = "answer_pass"
    alt = task_numbers(flip, audit)
    pend = [f"{r['model']} {r['retailer'][:-3]} {r['intent_id'][4:]}" for r in R if r["owner_pending"] == "y"]
    if not pend:
        return ""
    return (f"**Owner decisions still pending** ({'; '.join(pend)}): kept as judged (`answer_fail`) in every table. If both were decided pass: answerable pairs {base['answerable']} -> {alt['answerable']}; "
            + "; ".join(f"{name} task success {fmt(*base[m])} -> {fmt(*alt[m])}" for m, name in MODELS) + ".\n")


def changes(R: list) -> str:
    L = ["### 2. What the re-judge changed (decline judge 6 tool calls, decline v5; unverifiable rules judge_v2_2)\n"]
    def rj(name):
        p = OUT / name
        return read(p) if p.exists() else []
    for title, rows in (("decline_wrong re-judged with 6 tool calls (including the judge-filter disagreements)", rj("rejudge_declines_wrong.csv")),
                        ("decline_unverifiable re-judged with 6 tool calls", rj("rejudge_declines_unverifiable.csv"))):
        c = Counter((r["old_verdict"], r["new_verdict"]) for r in rows)
        ch = sum(v for (a, b), v in c.items() if a != b)
        L.append(f"- **{title}:** {len(rows)} (shop, request) verdicts, **{ch} change**; transitions: " + ", ".join(f"{a} -> {b}: {v}" for (a, b), v in sorted(c.items())) + ".")
    rules = rj("rejudge_rules.csv")
    c = Counter((r["old_verdict"], r["new_verdict"]) for r in rules)
    L.append(f"- **unverifiable answer-rule verdicts re-judged with judge_v2_2:** {len(rules)} (shop, page, rule) verdicts, **{sum(v for (a, b), v in c.items() if a != b)} change**; "
             + ", ".join(f"{a} -> {b}: {v}" for (a, b), v in sorted(c.items())) + ".")
    w = rj("rejudge_declines_wrong.csv")
    miss = [r for r in w if r["new_verdict"] == "wrong" and not r["new_candidate_url"]]
    L.append(f"- the 7 disagreement rows without candidate, quote and reason (InBagno b6fde1ff9f82, Jo-Bagno c9e79eea0f38 and 44cbef97fc3a x3, Bagnodistile 8fe806494d1c x2): see the sheet; "
             f"re-judged wrong verdicts that still have no candidate url: {len(miss)} (counted as unverifiable).")
    t = Counter((r["outcome_first_pass"], r["outcome_judge"]) for r in R if r["outcome_first_pass"] != r["outcome_judge"])
    L.append(f"- **runs whose outcome changed because of the re-judge:** {sum(t.values())} of {len(R)}: " + ", ".join(f"{a} -> {b}: {v}" for (a, b), v in sorted(t.items())) + ".")
    o = Counter((r["outcome_judge"], r["outcome"]) for r in R if r["outcome_judge"] != r["outcome"])
    L.append(f"- **owner corrections applied:** {sum(o.values())} runs: " + ", ".join(f"{a} -> {b}: {v}" for (a, b), v in sorted(o.items())) + ".\n")
    return "\n".join(L)


def agreement(R: list, sample_keys: list) -> str:
    """Judge-owner agreement on the 30 random rows from results/scored_v2/owner_marks.csv (row id, owner verdict, where the mark comes from).
    Before = first-pass outcome; after = outcome after the re-judge (before the owner's overrides)."""
    by = {(r["model"], r["retailer"], r["intent_id"]): r for r in R}
    marks = {(m["model"], m["retailer"], m["intent_id"]): m for m in read(OUT / "owner_marks.csv")}
    L = ["### 4. Judge agreement with the owner on the 30 random rows (computed from owner_marks.csv)\n",
         "`owner_marks.csv` holds one owner verdict per row (owner round 2 results, Dec 11): the owner marked individual rows and accepted all other random rows (`mark_source` records which). Before = first-pass outcome; after = outcome after the re-judge, before the owner overrides. The two remaining disagreements are the owner's calls against the judge. Iperceramica bfb7f433a612 is `answer_pass` under the frozen ±1 cm key (137 vs 138 cm), which is **physically doubtful**.\n",
         "| | agree / n | pending (no verdict) |", "|---|---|---|"]
    for label, field in (("before (first pass, 2-call decline judge)", "outcome_first_pass"), ("after (re-judge, before the owner's overrides)", "outcome_judge")):
        al = [(k, marks[k]) for k in sample_keys if marks[k]["owner_verdict"]]
        pend = sum(1 for k in sample_keys if not marks[k]["owner_verdict"])
        aa = sum(by[k][field] == m["owner_verdict"] for k, m in al)
        L.append(f"| {label} | {fmt(aa, len(al))} | {pend} |")
    moved = [k for k in sample_keys if by[k]["outcome_first_pass"] != by[k]["outcome_judge"]]
    dis = [k for k in sample_keys if marks[k]["owner_verdict"] and by[k]["outcome_judge"] != marks[k]["owner_verdict"]]
    L += ["", "Random rows whose verdict the re-judge changed: " + ("; ".join(f"{k[0]} {k[1][:-3]} {k[2][4:]}: {by[k]['outcome_first_pass']} -> {by[k]['outcome_judge']}" for k in moved) if moved else "none") + ".",
          "Rows where the judge (after the re-judge) still differs from a marked owner verdict: " + ("; ".join(f"{k[0]} {k[1][:-3]} {k[2][4:]}: judge {by[k]['outcome_judge']}, owner {marks[k]['owner_verdict']} ({marks[k]['mark_source']})" for k in dis) if dis else "none") + ".\n"]
    return "\n".join(L)


def correct_rejudge_section(R: list) -> str:
    p = OUT / "rejudge_declines_correct.csv"
    if not p.exists():
        return ""
    rows = read(p)
    ran = [r for r in rows if r["new_verdict"]]
    notrun = [r for r in rows if not r["new_verdict"]]
    L = ["### 5. Re-judge of the 2-call `decline_correct` verdicts on hit-declines (6 tool calls, decline v5)\n",
         f"After the spot check (20 of 30 re-judged, 4 flips) the owner ordered the re-judge of all remaining hit-decline `decline_correct` verdicts. Verdicts are shared per (shop, request), so the unit is the shop-request pair: "
         f"**{len(rows)} pairs** ({sum(len(r['runs_affected'].split('+')) for r in rows)} runs over both models and all draws); {sum(r['source'] == 'spotcheck' for r in rows)} were already re-judged by the spot check, "
         f"{sum(r['source'] == 'rejudge_correct' for r in rows)} in this round" + (f", **{len(notrun)} not run (budget cap)**" if notrun else "") + ".\n",
         "| | pairs | stayed correct | flipped to wrong | flipped to unverifiable | flip rate (Wilson) |", "|---|---|---|---|---|---|"]
    for label, rs in (("spot check pairs", [r for r in ran if r["source"] == "spotcheck"]), ("this round", [r for r in ran if r["source"] == "rejudge_correct"]), ("all re-judged", ran)):
        c = Counter(r["new_verdict"] for r in rs)
        L.append(f"| {label} | {len(rs)} | {c['correct']} | {c['wrong']} | {c['unverifiable']} | {fmt(c['wrong'] + c['unverifiable'], len(rs))} |")
    L += ["", "**Runs affected, by type of flip (final outcome of the run before the owner overrides: a `wrong` without a candidate url counts as unverifiable):**\n", "| model | runs re-judged | stayed correct | to decline_wrong | to decline_unverifiable |", "|---|---|---|---|---|"]
    for m, name in MODELS:
        rs = [r for r in R if r["model"] == m and r["rejudge_note"] and r["outcome_first_pass"] == "decline_correct" and r["how"] == "judge with filter hits"]
        keys = {(x["retailer"], x["intent_id"]) for x in ran}
        done = [r for r in R if r["model"] == m and r["how"] == "judge with filter hits" and r["outcome_first_pass"] == "decline_correct" and (r["retailer"], r["intent_id"]) in keys]
        c = Counter(r["outcome_judge"] for r in done)
        L.append(f"| {name} | {len(done)} | {c['decline_correct']} | {c['decline_wrong']} | {c['decline_unverifiable']} |")
    L.append("")
    for r in ran:
        if r["new_verdict"] != "correct":
            L.append(f"- {r['runs_affected']} {r['retailer'][:-3]} {r['intent_id'][4:]}: correct -> {r['new_verdict']}" + (f" ({r['new_candidate_url']})" if r["new_candidate_url"] else ""))
    L.append("")
    return "\n".join(L)


def deghi_note() -> str:
    key = json.loads((ROOT / "answer_keys_v2" / "fv1_00ddbcc1d4e4.json").read_text(encoding="utf-8"))
    rule = next(c["rule"] for c in key["constraints"] if c["constraint"].startswith("altezza"))
    return ("### 6. Deghi `fv1_00ddbcc1d4e4` (mixer for a countertop basin): total height or spout height?\n\n"
            f"Key rule (hard, `altezza bocca erogazione`): \"{rule}\".\n\n"
            "The rule is about the **spout height from the counter** (`bocca di erogazione dal piano`), not the total height of the mixer. The Mamba page (Deghi, `miscelatore-lavabo-alto-in-ottone-cromo-mamba`) states "
            "`Altezza: 28 cm`, `Lunghezza canna: 16,4 cm`, `Sezione Base: Ø 5,5 cm` and never says what `Altezza` measures; the spout outlet cannot be higher than the mixer's total height, so 28 cm is at best the "
            "boundary and normally above the real spout height. The first judge accepted `Altezza 28 cm` as the spout height. **Owner decision (Dec 11): the verdict is `decline_unverifiable`, not `decline_wrong`**; applied to "
            "the Qwen and GPT draw-0 runs through owner_overrides.csv. (By contrast the Jo-Bagno page states `Altezza bocca erogazione mm 255`, which is the spout and is below 28 cm.)\n")
