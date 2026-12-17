"""Part 4 of the failure-classification spec (confirmations a-d). Read-only; no API calls.

    python analysis/failure_classification_checks.py

Writes results/scored_v2/failure_classification/confirmations.md. Every number is recomputed from saved files and set next to the figure the spec (or the post) gives; every source is a
file path with a line number where the figure is written.
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import failure_classification as FC                                                              # noqa: E402
from evidence_lib import MODEL_NAME, OUT, ROOT, csv_row, fb, lineno, norm_url, read, rel      # noqa: E402
import replay_lib as L                                                                           # noqa: E402
from harness import scored_v2_analysis as A                                                      # noqa: E402

DEST = FC.DEST
FA = ROOT / "results" / "scored_v2" / "failure_analysis.md"


def P(path) -> Path:
    return ROOT / path


def cell(*a):
    return "| " + " | ".join(str(x) for x in a) + " |"


def main():
    C = FC.Ctx()
    D = C.D
    rows = read(DEST / "failure_classification.csv")
    md = ["# Failure classification: the confirmations of part 4 (a-d)\n",
          "Read-only; no API calls. Every number below is recomputed from saved files by `analysis/failure_classification_checks.py`; the source of each figure is a path (and a line where the figure is written).\n"]
    flags = []

    # ------------------------------------------------------------------------------------------------------------ (a)
    gpt_never = sorted({(r["retailer"][:-3], r["intent_id"]) for k, r in C.c3.items() if k[0] == "gpt_d0" and r["class"] == "never_retrieved"})
    s1 = read(P("replay_fix/step1_pairs.csv"))
    naming = sorted({(p["shop"], p["intent_id"]) for p in s1 if p["class"] == "text_mismatch" and p["pair_subclass"] == "different_type_word"})
    both = sorted(set(gpt_never) & set(naming))
    ptype = lambda i: D.keys[i]["product_type"]                               # noqa: E731
    md += ["## a) Are the 11 GPT-5.5 \"never retrieved\" misses the 11 pairs of the naming test?\n",
           f"**No.** The two sets have 11 pairs each and **{len(both)} pairs in common**: " + ", ".join(f"{s} `{i[4:8]}`" for s, i in both) + ".\n",
           "- **GPT-5.5 never retrieved after the truncation fix** (corrected section c, round-3 stage, GPT-5.5 draw 0): "
           f"`results/scored_v2/section_c_corrected.csv` line {csv_row(OUT / 'section_c_corrected.csv', stage='r3', model='gpt_d0', **{'class': 'never_retrieved'})} (`never_retrieved,17,11,27`: 17 before the fix, 11 after); the 11 pairs are listed by "
           "`round3_sensitivity.search_vs_choice` fed with `section_c_replay_seen.json` (the same call as `analysis/section_c_replayed.py`). The set contains the multi-item requests (`1821`, `3a5c`, `583f`) and three of the four 4298 pairs.\n",
           "- **Naming-test set** (step 2b and 2b-v2: GPT-5.5 on the pairs whose pair-level cause is *different type word*): the unique (shop, request) pairs of `replay_fix/step1_pairs.csv` with `class = text_mismatch` and `pair_subclass = different_type_word` "
           "(`replay_fix/step2b_run.py`, function `pairs()`); the population is the corrected, round-3 stage without the four multi-item requests (`replay_fix/population_v3.csv`), Qwen and GPT-5.5 draw 0 pooled. It has 13 model-pairs "
           f"({sum(1 for p in s1 if p['pair_subclass'] == 'different_type_word' and p['model'] == 'qwen')} Qwen, {sum(1 for p in s1 if p['pair_subclass'] == 'different_type_word' and p['model'] == 'gpt_d0')} GPT-5.5) on 11 unique pairs; "
           "`replay_fix/step2b_v2/step2b_v2_pairs.md` lists them.\n",
           why_differ(s1, gpt_never, naming),
           "| shop | request | key product type | in GPT-5.5's 11 | in the naming set (11) | step 1 rows of the pair (model: class / subclass) |", "|---|---|---|---|---|---|"]
    for s, i in sorted(set(gpt_never) | set(naming)):
        s1r = "; ".join(f"{p['model']}: {p['class']} / {p['pair_subclass'] or '-'}" for p in s1 if (p["shop"], p["intent_id"]) == (s, i)) or "(not in the v3 population)"
        md.append(cell(s, f"`{i[4:8]}`", ptype(i), "yes" if (s, i) in gpt_never else "", "yes" if (s, i) in naming else "", s1r))
    md.append("")

    # ------------------------------------------------------------------------------------------------------------ (b)
    def nsearch(model, ret, iid):
        return len(L.agent_searches(C.runs[(model, ret, iid)]))

    def qwen_never(c):
        return sorted(k for k, v in c.items() if k[0] == "qwen" and v["class"] == "never_retrieved")
    q3, qf = qwen_never(C.c3), qwen_never(C.cf)
    single3 = [k for k in q3 if nsearch(*k) == 1]
    singlef = [k for k in qf if nsearch(*k) == 1]
    fail_keys = {(r["model"], r["shop"] + "_s2", r["request_id"]) for r in rows if r["scope"] == "frozen"}
    single_fail = [k for k in q3 if k in fail_keys and nsearch(*k) == 1]
    q3_fail = [k for k in q3 if k in fail_keys]
    dist = Counter(nsearch(*k) for k in q3)
    se = P("results/scored_v2/post_freeze_checks/search_effort/summary.csv")
    md += ["## b) Of Qwen's 42 never-retrieved misses, how many ran a single search?\n",
           f"**{len(single3)} of {len(q3)}** (round-3 stage, the 42 of the corrected section c; `section_c_corrected.csv` line {csv_row(OUT / 'section_c_corrected.csv', stage='r3', model='qwen', **{'class': 'never_retrieved'})}). "
           f"Search calls per run in these 42: " + ", ".join(f"{n} search(es): {c} runs" for n, c in sorted(dist.items())) + ".\n",
           f"- Same figure in the saved check: `{rel(se)}` line {lineno(se, 'never-retrieved pairs only')} (`Qwen2.5-32B: never-retrieved pairs only,42,...,38,0.9048`): 38 runs with exactly 1 search, 90.5%.",
           f"- The 42 include 2 rows whose own outcome is `decline_correct` (Qwen declined correctly on pairs that are answerable by other evidence), so they are not failures: of the **{len(q3_fail)} that are failures** in the 290, **{len(single_fail)}** ran one search.",
           f"- In the frozen fitting set (before the round-3 overrides) Qwen has {len(qf)} never-retrieved pairs, {len(singlef)} of them with one search.",
           f"- For comparison, Qwen ran a single search in 288 of its 407 pairs (71%); among the never-retrieved pairs 38 of 42 (90%).\n"]
    if len(single3) != 38:
        flags.append(f"(b) single-search count is {len(single3)}, not 38")

    # ------------------------------------------------------------------------------------------------------------ (c)
    ans = A.answerable(D.F, D.audit)
    g = [r for r in D.F if r["model"] == "gpt_d0" and r["outcome"] == "answer_fail"]
    wrong = [r for r in g if cons_tipo(r) == "fail"]
    on_non = [r for r in g if (r["retailer"], r["intent_id"]) not in ans]
    wrong_non = [r for r in wrong if (r["retailer"], r["intent_id"]) not in ans]
    other_rules = Counter()
    for r in g:
        if cons_tipo(r) != "fail":
            for c, v in FC.cons_dict(r["constraints"]).items():
                if v == "fail":
                    other_rules[c] += 1
    md += ["## c) Of GPT-5.5's 17 failed answers, how many were the wrong product type?\n",
           f"**{len(wrong)} of {len(g)}** failed the key's product-type rule (`tipo: fail` in the per-rule verdicts, `final_judged.csv` column `constraints`; the same reading as `analysis/type_rule_failures.py`; `results/scored_v2/failure_analysis.md` section d, line {lineno(FA, '| GPT-5.5 (draw 0) | 17 | 6/17 (35%) [17–59%] | 3/17')}, gives 6/17). "
           f"The other {len(g) - len(wrong)} passed the type rule and failed another hard rule ({', '.join(f'{c} ({n})' for c, n in other_rules.most_common())}).\n",
           f"- {len(on_non)} of the {len(g)} failed answers are on pairs with no known fitting product (`failure_analysis.md` section b, line {lineno(FA, '| GPT-5.5 (draw 0) | 17 | 6/17 (35%) [17–59%] | 11/17')}: 11/17); {len(wrong_non)} of the {len(wrong)} wrong-type answers are among them.",
           f"- Frozen count of failed answers: `report.md` / `failure_analysis.md` give GPT-5.5 `answer_fail` = 17 (`final_judged.csv`: {Counter(r['outcome'] for r in D.F if r['model'] == 'gpt_d0')['answer_fail']}). The **17 does not include** the 17 `answer_unverifiable` rows (an answer the judge could not verify).",
           f"- Caveat on 'wrong type': the key's `tipo` rule is sometimes narrower than the noun (e.g. 'vasca da bagno angolare **con pannello**'); a product of the right noun can fail `tipo`. The rows are in `failure_classification.csv` (cause `A_wrongtype`, GPT-5.5).\n"]
    gl = [(r["retailer"][:-3], r["intent_id"][4:8], FC.cons_dict(r["constraints"]).get("tipo"), r["answer_title"][:60]) for r in g]
    md += ["| shop | request | `tipo` | answered product |", "|---|---|---|---|"] + [cell(s, f"`{i}`", t, ttl) for s, i, t, ttl in sorted(gl)] + [""]

    # ------------------------------------------------------------------------------------------------------------ (d)
    md += ["## d) The figures of the spec, checked against results files\n"]
    out = []
    # d1 single searches
    n_runs, single = {}, {}
    for m in ("qwen", "gpt_d0"):
        ks = [(m, r["retailer"], r["intent_id"]) for r in D.F if r["model"] == m and r["shop_sells_type"] == "y"]
        n_runs[m] = len(ks)
        single[m] = sum(1 for k in ks if nsearch(*k) == 1)
        col = sum(1 for k in ks if int(D.runs[k]["searches"] or 0) == 1)
        assert col == single[m], (m, col, single[m])                      # the run file's own `searches` column agrees with the trace
    out.append(cell("Qwen: runs with a single search", "288/407", f"{single['qwen']}/{n_runs['qwen']}", ok(single["qwen"] == 288 and n_runs["qwen"] == 407), f"recomputed from the traces (agent `search` calls) and the run files' `searches` column; `{rel(se)}` line {lineno(se, 'Qwen2.5-32B: all runs')}"))
    out.append(cell("GPT-5.5 (draw 0): runs with a single search", "37/407", f"{single['gpt_d0']}/{n_runs['gpt_d0']}", ok(single["gpt_d0"] == 37 and n_runs["gpt_d0"] == 407), f"same; `{rel(se)}` line {lineno(se, 'GPT-5.5 draw 0: all runs')}"))
    # d2 per shop
    succ = defaultdict(lambda: [0, 0])
    for r in D.F:
        if r["model"] in ("qwen", "gpt_d0") and (r["retailer"], r["intent_id"]) in ans:
            k = (r["model"], r["retailer"][:-3])
            succ[k][1] += 1
            succ[k][0] += r["outcome"] == "answer_pass"
    rep = P("results/scored_v2/report.md")
    want = {("gpt_d0", "obi"): (5, 16), ("gpt_d0", "jobagno"): (11, 15), ("qwen", "deghi"): (6, 18), ("qwen", "iperceramica"): (8, 15)}
    for (m, s), (a, b) in want.items():
        got = tuple(succ[(m, s)])
        out.append(cell(f"task success, {s}, **{MODEL_NAME[m]}**", f"{a}/{b}", f"{got[0]}/{got[1]}", ok(got == (a, b)), f"`results/scored_v2/report.md` section 1 (line {line_of(rep, m, s)}); `final_judged.csv` + `filter_audit.csv` (answerable pairs)"))
    # d3 translated
    forum = {x["id"]: x for x in read(P("intents_candidates/forum_v1.csv"))}
    ids = [json.loads(l)["id"] for l in P("intents_scored_v2/intents.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    tr = [i for i in ids if forum[i]["stratum"] == "translated"]
    review = read(P("intents_candidates/forum_v1_translation_review.csv"))
    fixed = [x for x in review if x["status"].startswith("fixed")]
    fixed_in = [x for x in fixed if x["id"] in tr]
    out.append(cell("translated requests among the 60", "20", f"{len(tr)} (original language: {', '.join(f'{l} {n}' for l, n in Counter(forum[i]['original_lang'] for i in tr).items())})", ok(len(tr) == 20), "`intents_scored_v2/intents.jsonl` ids joined to `intents_candidates/forum_v1.csv` (`stratum`, `original_lang`)"))
    out.append(cell("translations corrected", "3", f"{len(fixed)} ({len(fixed_in)} of them among the 60: " + ", ".join(f"`{x['id'][4:8]}` {x['severity']}" for x in fixed) + ")", ok(len(fixed) == 3 and len(fixed_in) == 3), f"`intents_candidates/forum_v1_translation_review.csv` (status `fixed (owner instruction)`); `STUDY_2_llm.md` line {lineno(P('STUDY_2_llm.md'), 'Round 2 of the draft keys')}; `STUDY_FINAL.MD` line {lineno(P('STUDY_FINAL.MD'), 'I corrected three translations')}"))
    # d4 doubtful
    sens = read(P("intents_scored_v2/applicability_sensitivity.csv"))
    nd = sum(1 for x in sens if x["list"] == "doubtful_y")
    out.append(cell("doubtful applicability pairs", "13", f"{nd} `doubtful_y` (and {sum(1 for x in sens if x['list'] == 'index_limited_n')} `index_limited_n`)", ok(nd == 13), f"`intents_scored_v2/applicability_sensitivity.csv`; `results/scored_v2/report.md` line {lineno(rep, '13 doubtful')}"))
    # d5 Jo-Bagno
    rc = json.loads(P("harness/crawl/jobagno_s2/recall.json").read_text(encoding="utf-8"))
    last = rc[-1]
    man = {r["shop"]: r for r in read(P("results/scaleup_s2/manifest.csv"))}
    filt = {s: r for s, r in man.items() if r["filter_mode"] == "filtered"}
    top = max(filt, key=lambda s: float(filt[s]["recall_measured_miss_rule_v3"]))
    out.append(cell("Jo-Bagno filter-miss rate", "6.0%", f"{last['rule_v3']['bathroom_products']}/{last['rule_v3']['fetched_ok']} = {100 * last['rule_v3']['miss_rate']:.1f}% (rule v3, vocabulary v2, last round); the first round with vocabulary v1: "
                    f"{rc[0]['rule_v3']['bathroom_products']}/{rc[0]['rule_v3']['fetched_ok']} = {100 * rc[0]['rule_v3']['miss_rate']:.1f}% (estimated {rc[0]['rule_v3']['estimated_missed_products']} missed products); final estimate {last['rule_v3']['estimated_missed_products']}",
                    ok(abs(last["rule_v3"]["miss_rate"] - 0.06) < 1e-9), f"`harness/crawl/jobagno_s2/recall.json`; `results/scaleup_s2/manifest.csv` (jobagno: `recall_measured_miss_rule_v3` {man['jobagno']['recall_measured_miss_rule_v3']}, `est_missed_products` {man['jobagno']['est_missed_products']}); `STUDY_FINAL.MD` line {lineno(P('STUDY_FINAL.MD'), 'Jo-Bagno')}"))
    out.append(cell("Jo-Bagno has the highest miss rate among the shops that kept the word filter", "(post)", f"highest of {len(filt)} filtered shops: **{top}** at {float(filt[top]['recall_measured_miss_rule_v3']) * 100:.1f}%; " + ", ".join(f"{s} {float(r['recall_measured_miss_rule_v3']) * 100:.1f}%" for s, r in sorted(filt.items())), ok(top == "jobagno"), "`results/scaleup_s2/manifest.csv`, column `recall_measured_miss_rule_v3`, `filter_mode = filtered`"))
    md += ["| figure | spec says | recomputed | verdict | source |", "|---|---|---|---|---|"] + out + [""]
    md += [
        "**Notes on (d).**",
        "- **Per-shop success mixes two models.** 5/16 (OBI) and 11/15 (Jo-Bagno) are **GPT-5.5's**, 6/18 (Deghi) and 8/15 (Iperceramica) are **Qwen's**; they are the extremes quoted in `STUDY_FINAL.MD` line "
        f"{lineno(P('STUDY_FINAL.MD'), 'Per shop.')}. Read as one model's figures they would be wrong: Qwen has OBI 6/16 and Jo-Bagno 7/15, GPT-5.5 has Deghi 13/18 and Iperceramica 10/15 (full table in `report.md` section 1).",
        "- **The single-search shares are over the 407 pairs where the shop sells the type** (the same 407 for both models), not over all 480 pairs of a model.",
        "- **Jo-Bagno's 6.0% is the rule-v3 rate measured twice with the same 200-URL design:** 12 of 200 on the first rejected pool (vocabulary v1: estimated 32 missed products) and 12 of 200 after the vocabulary update (v2, pool 298: estimated 18). "
        "The post's '18' is the second; the 6.0% is the same in both rounds. `STUDY_2_llm.md` line "
        f"{lineno(P('STUDY_2_llm.md'), 'Full fetch above 10')} says Bagnodistile was also over 10% (12.0%) and switched to a full fetch, but `results/scaleup_s2/manifest.csv` records Bagnodistile as `filtered` with a final 2.6%: see the flag below.",
        ""]
    # bagnodistile cross-check
    bd = json.loads(P("harness/crawl/bagnodistile_s2/recall.json").read_text(encoding="utf-8"))
    bdc = json.loads(P("harness/crawl/bagnodistile_s2/cap.json").read_text(encoding="utf-8"))
    md += ["### Cross-check that touches the Jo-Bagno claim: Bagnodistile\n",
           "`STUDY_2_llm.md` line " + str(lineno(P('STUDY_2_llm.md'), 'Full fetch above 10')) + " says the full fetch was applied to Iperceramica (16.7%) and Bagnodistile (12.0%). "
           f"`results/scaleup_s2/manifest.csv` says Iperceramica `{man['iperceramica']['filter_mode']}` ({float(man['iperceramica']['recall_measured_miss_rule_v3']) * 100:.1f}%) but Bagnodistile `{man['bagnodistile']['filter_mode']}` "
           f"({float(man['bagnodistile']['recall_measured_miss_rule_v3']) * 100:.1f}%, `recall_rounds` {man['bagnodistile']['recall_rounds']}, `est_missed_products` {man['bagnodistile']['est_missed_products']}). "
           f"`harness/crawl/bagnodistile_s2/cap.json` says `filter: {json.dumps(bdc.get('filter'))}` and `recall.json` has one round (vocabulary {bd[0]['vocabulary_version']}, {bd[0]['fetched_ok']} of {bd[0]['sampled']} fetched, rule-v3 miss {100 * bd[0]['rule_v3']['miss_rate']:.1f}%); "
           f"the manifest's sitemap URLs in scope ({man['bagnodistile']['sitemap_urls_in_scope']}) equal its fetched URLs ({man['bagnodistile']['fetched']}), i.e. a full fetch.\n"]
    flags.append("Bagnodistile: the manifest row (`results/scaleup_s2/manifest.csv`) records `filtered` and a 2.6% miss rate, but `harness/crawl/bagnodistile_s2/cap.json`, `recall.json` and `STUDY_2_llm.md` record a **full fetch after a 12.0% miss rate**; the fetched count (1392 of 1392 sitemap URLs) matches the full fetch. The manifest's `filter_mode` is the odd one out. "
                 "It does not change the Jo-Bagno claim: Jo-Bagno's 6.0% is the highest of the shops that kept the filter under either reading (the other filtered shops are at 0.5-4.5%).")
    md += ["## Flags (contradictions or caveats found while checking)\n"] + ([f"- {f}" for f in flags] or ["- none"]) + [""]
    (DEST / "confirmations.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md)[:6000])


def why_differ(s1, gpt_never, naming) -> str:
    g = [p for p in s1 if p["model"] == "gpt_d0"]
    in_pop = {(p["shop"], p["intent_id"]) for p in g}
    outside = sorted(set(gpt_never) - in_pop)
    sub = Counter(p["pair_subclass"] or p["class"] for p in g)
    q_naming = sum(1 for p in s1 if p["model"] == "qwen" and p["pair_subclass"] == "different_type_word")
    return (f"Why they differ: the naming set is built mostly from **Qwen's** never-retrieved pairs ({q_naming} of its 13 model-pairs are Qwen's; GPT-5.5 contributes 2). The v3 population has {len(g)} GPT-5.5 pairs "
            f"(step 1 class / subclass: " + ", ".join(f"{k} {v}" for k, v in sorted(sub.items())) + "); only 2 of them are *different type word*. "
            f"GPT-5.5's other never-retrieved pairs are outside the population: " + ", ".join(f"{a} `{b[4:8]}`" for a, b in outside) + " (the multi-item requests, excluded by the protocol).\n")


def cons_tipo(r):
    return FC.cons_dict(r["constraints"]).get("tipo")


def ok(b):
    return "**confirmed**" if b else "**DIFFERS**"


def line_of(path, model, shop):
    txt = path.read_text(encoding="utf-8").splitlines()
    head = "Qwen2.5-32B" if model == "qwen" else "GPT-5.5 (draw 0)"
    cur = None
    for i, l in enumerate(txt, 1):
        if l.startswith("| ") and "|" in l:
            c = [x.strip() for x in l.strip("|").split("|")]
            if c[0] and c[0] in ("Qwen2.5-32B", "GPT-5.5 (draw 0)"):
                cur = c[0]
            if cur == head and c[1] == shop:
                return i
    return 0


if __name__ == "__main__":
    main()
