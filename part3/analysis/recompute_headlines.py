"""Recompute the paper's headline numbers from the released tables only (no withheld input, standard library only).

    python analysis/recompute_headlines.py      (run from release/part3/; writes results/recompute_report.md)

Each check states the paper's number, the number recomputed from results/*.csv, and whether they match. Checks that need a table that is not
part of the release are listed as NOT RECOMPUTABLE with the reason; nothing is skipped silently.
"""
import csv
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
R = HERE / "results"
Z = 1.959964


def wilson(k, n):
    if n == 0:
        return (float("nan"),) * 2
    p, d = k / n, 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def fmt(k, n):
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100 * k / n:.0f}%, {100 * lo:.0f}–{100 * hi:.0f}%)"


def read(name):
    with (R / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


rows = read("per_run.csv")
CHECKS = []          # (section, what, paper, recomputed, status)


def check(section, what, paper, got):
    CHECKS.append((section, what, str(paper), str(got), "match" if str(paper) == str(got) else "DIFFERENT"))


def skip(section, what, paper, why):
    CHECKS.append((section, what, str(paper), "", "NOT RECOMPUTABLE: " + why))


Q = [r for r in rows if r["model"] == "qwen"]
G0 = [r for r in rows if r["model"] == "gpt" and r["draw"] == "0"]
APP = lambda rs: [r for r in rs if r["shop_sells_type"] == "y"]

# ------------------------------------------------------------------------------ section 3
check("3.1", "request-shop pairs", 480, len(Q))
check("3.1", "pairs where the shop sells the type", 407, len(APP(Q)))
check("3.1", "pairs outside the scoring", 73, len(Q) - len(APP(Q)))
check("3.2", "GPT-5.5 answers/declines on the 407 (declined 315 = right on 315 if it declined all)", 315, len([r for r in APP(G0) if r["decision"] == "decline"]))


def headline(rs, ans, ext, outcome):
    out = {}
    for m, name in (("qwen", "Qwen"), ("gpt", "GPT-5.5")):
        mine = {r["pair_id"]: r for r in rs if r["model"] == m and (r["draw"] == "0") and r["shop_sells_type"] == "y"}
        a = [k for k, r in mine.items() if r[ans] == "1"]
        ae = [k for k, r in mine.items() if r[ext] == "1"]
        out[m] = (len(a), sum(mine[k][outcome] == "answer_pass" for k in a), len(ae), sum(mine[k][outcome] == "answer_pass" for k in ae))
    return out


H = headline(rows, "answerable", "answerable_ext", "outcome")
check("Abstract/F1", "answerable pairs", 92, H["gpt"][0])
check("Abstract/F1", "GPT-5.5 task success", "58/92 (63%, 53–72%)", fmt(H["gpt"][1], H["gpt"][0]))
check("Abstract/F1", "Qwen task success", "38/92 (41%, 32–52%)", fmt(H["qwen"][1], H["qwen"][0]))
check("F1", "robustness GPT-5.5", "42/75 (56%, 45–67%)", fmt(H["gpt"][3], H["gpt"][2]))
check("F1", "robustness Qwen", "31/85 (36%, 27–47%)", fmt(H["qwen"][3], H["qwen"][2]))

# ------------------------------------------------------------------------------ finding 2 and the section 6 table
for m, name, exp in (("qwen", "Qwen", dict(ans=182, passed=38, failed=117, unv=27, dec=225, dcor=174, dwr=27, dun=24)),
                     ("gpt", "GPT-5.5", dict(ans=92, passed=58, failed=17, unv=17, dec=315, dcor=254, dwr=18, dun=43))):
    rs = [r for r in APP(rows) if r["model"] == m and r["draw"] == "0"]
    c = Counter(r["outcome"] for r in rs)
    check("6", f"{name} answered", exp["ans"], sum(r["decision"] == "answer" for r in rs))
    check("6", f"{name} answer passes every rule", exp["passed"], c["answer_pass"])
    check("6", f"{name} answer fails a rule", exp["failed"], c["answer_fail"])
    check("6", f"{name} answer unverifiable", exp["unv"], c["answer_unverifiable"])
    check("6", f"{name} declined", exp["dec"], sum(r["decision"] == "decline" for r in rs))
    check("6", f"{name} decline correct (filter + judge)", exp["dcor"], c["decline_correct"] + c["decline_correct_filter"])
    check("6", f"{name} decline wrong", exp["dwr"], c["decline_wrong"])
    check("6", f"{name} decline unverifiable", exp["dun"], c["decline_unverifiable"])
right = lambda m: sum(r["outcome"] in ("answer_pass", "decline_correct", "decline_correct_filter") for r in APP(rows) if r["model"] == m and r["draw"] == "0")
check("6", "right outcome GPT-5.5 (312/407)", 312, right("gpt"))
check("6", "right outcome Qwen (212/407)", 212, right("qwen"))
A = {r["pair_id"] for r in G0 if r["answerable"] == "1"}
check("6", "a model that declined every pair would be right on (pairs with no known fitting product)", 315, len({r["pair_id"] for r in APP(G0)} - A))

# agent failures and non-applicable answers
for m, name, e in (("qwen", "Qwen", (153, 9)), ("gpt", "GPT-5.5", (36, 1))):
    rs = [r for r in rows if r["model"] == m and r["draw"] == "0"]
    c = Counter(r["outcome"] for r in rs)
    check("6", f"{name} agent-attributable failures of 480", e[0], c["answer_fail"] + c["decline_wrong"] + c["answer_on_non_applicable"])
    check("6/F2", f"{name} answers on the 73 pairs without the type", e[1], c["answer_on_non_applicable"])

# F2: failed answers on pairs that are not answerable, and the type rule
qf = [r for r in Q if r["outcome"] == "answer_fail"]
check("F2", "Qwen failed answers on pairs with no known fitting product", 95, sum(r["answerable"] == "0" for r in qf))
check("F2", "... of which the type rule failed", 66, sum(r["answerable"] == "0" and r["type_rule_failed"] == "1" for r in qf))

# F3: search effort
for m, name, med, one in (("qwen", "Qwen", 1, 288), ("gpt", "GPT-5.5", 6, 37)):
    ns = [int(r["n_searches"]) for r in APP(rows) if r["model"] == m and r["draw"] == "0"]
    check("F3", f"{name} median searches per request", med, statistics.median(ns))
    check("F3", f"{name} runs with a single search", one, sum(n == 1 for n in ns))
q = sorted(int(r["n_searches"]) for r in APP(Q))
g = sorted(int(r["n_searches"]) for r in APP(G0))
qt = lambda xs, p: statistics.quantiles(xs, n=4, method="inclusive")[p]
check("fn 32", "Qwen quartiles of searches per request", "1 / 1 / 2", " / ".join(f"{qt(q, i):g}" for i in range(3)))
check("fn 32", "GPT-5.5 quartiles", "4 / 6 / 8", " / ".join(f"{qt(g, i):g}" for i in range(3)))

# stability
by = defaultdict(dict)
for r in rows:
    if r["model"] == "gpt":
        by[r["pair_id"]][r["draw"]] = r["outcome"]
tri = {k: v for k, v in by.items() if len(v) == 3}
check("6", "pairs run three times", 42, len(tri))
check("6", "same judged outcome in all three draws", "37/42 (88%, 75–95%)", fmt(sum(len(set(v.values())) == 1 for v in tri.values()), len(tri)))

# per shop
ps = lambda m, shop: [r for r in APP(rows) if r["model"] == m and r["draw"] == "0" and r["shop"] == shop]
aps = {s: sum(r["answerable"] == "1" for r in ps("gpt", s)) for s in sorted({r["shop"] for r in rows})}
check("6", "answerable pairs per shop, smallest and largest", "2 / 18", f"{min(aps.values())} / {max(aps.values())}")
for m, shop, exp in (("gpt", "obi", "5/16 (31%, 14–56%)"), ("gpt", "jobagno", "11/15 (73%, 48–89%)"), ("qwen", "deghi", "6/18 (33%, 16–56%)"), ("qwen", "iperceramica", "8/15 (53%, 30–75%)")):
    a = [r for r in ps(m, shop) if r["answerable"] == "1"]
    check("6", f"{m} at {shop}", exp, fmt(sum(r["outcome"] == "answer_pass" for r in a), len(a)))

# re-judge
check("F7", "runs whose outcome changed because of the re-judge", "68 of 1044", f"{sum(r['outcome_first_pass'] != r['outcome_judge'] for r in rows)} of {len(rows)}")

# multi-item requests: answers whose product field named two products were scored unverifiable without the judge ("answer url not in the shop's records")
mg = [r for r in rows if r["multi_item_request"] == "1" and r["how"] == "answer url not in the shop's records" and r["draw"] == "0"]
check("6", "answers that named two products on the first three multi-item requests: GPT-5.5 / Qwen", "7 / 1", f"{sum(r['model'] == 'gpt' for r in mg if r['request_hash'][4:8] != '583f')} / {sum(r['model'] == 'qwen' for r in mg if r['request_hash'][4:8] != '583f')}")
gm = [r for r in mg if r["model"] == "gpt" and r["request_hash"][4:8] != "583f"]
aff = sum(r["answerable"] == "1" for r in gm)
check("6", "GPT-5.5's affected pairs that are answerable", 3, aff)
check("6", "GPT-5.5 task success if those were passes", "61 of 92 (66%, 56–75%)", fmt(H["gpt"][1] + aff, 92).replace("/", " of ", 1).replace(" (", " (", 1))

# ------------------------------------------------------------------------------ after the owner review (round 3)
def r3stage(rs, drop_multi):
    rs = [r for r in rs if not (drop_multi and r["multi_item_request"] == "1")]
    res = {}
    for m in ("qwen", "gpt"):
        mine = {r["pair_id"]: r for r in rs if r["model"] == m and r["draw"] == "0" and r["shop_sells_type"] == "y"}
        a = [k for k, r in mine.items() if r["answerable_round3"] == "1"]
        ae = [k for k, r in mine.items() if r["answerable_ext_round3"] == "1"]
        allm = [r for r in rs if r["model"] == m and r["draw"] == "0"]
        c = Counter(r["outcome_round3"] for r in allm)
        res[m] = (len(a), sum(mine[k]["outcome_round3"] == "answer_pass" for k in a), len(ae), sum(mine[k]["outcome_round3"] == "answer_pass" for k in ae),
                  c["answer_fail"] + c["decline_wrong"] + c["answer_on_non_applicable"], len(allm))
    return res


S1, S2 = r3stage(rows, False), r3stage(rows, True)
check("6 review", "answerable pairs after review", 85, S1["gpt"][0])
check("6 review", "Qwen task success after review", "37/85", f"{S1['qwen'][1]}/{S1['qwen'][0]}")
check("6 review", "GPT-5.5 task success after review", "58/85", f"{S1['gpt'][1]}/{S1['gpt'][0]}")
check("6 review", "robustness after review Qwen / GPT-5.5", "31/79 and 42/69", f"{S1['qwen'][3]}/{S1['qwen'][2]} and {S1['gpt'][3]}/{S1['gpt'][2]}")
check("6 review", "agent failures after review Qwen / GPT-5.5", "150/480 and 32/480", f"{S1['qwen'][4]}/{S1['qwen'][5]} and {S1['gpt'][4]}/{S1['gpt'][5]}")
check("6 review", "without the 4 multi-item requests: answerable", 72, S2["gpt"][0])
check("6 review", "without multi-item: Qwen / GPT-5.5 success", "32/72 and 51/72", f"{S2['qwen'][1]}/{S2['qwen'][0]} and {S2['gpt'][1]}/{S2['gpt'][0]}")
check("6 review", "without multi-item: robustness Qwen / GPT-5.5", "29/69 and 36/57", f"{S2['qwen'][3]}/{S2['qwen'][2]} and {S2['gpt'][3]}/{S2['gpt'][2]}")
check("6 review", "without multi-item: agent failures Qwen / GPT-5.5", "134/448 and 30/448", f"{S2['qwen'][4]}/{S2['qwen'][5]} and {S2['gpt'][4]}/{S2['gpt'][5]}")

# ------------------------------------------------------------------------------ section 5
FC = read("failure_classification/failure_classification_frozen_reduced.csv")
cnt = Counter((r["model"], r["cause"]) for r in FC)
tot = Counter(r["model"] for r in FC)
check("5", "failures Qwen / GPT-5.5", "195 / 95", f"{tot['qwen']} / {tot['gpt_d0']}")
for cause, label, e in (("A_effort", "stopped early", (41, 0)), ("A_wrongtype", "different kind of product", (66, 5)), ("OTHER", "right kind when nothing fitted / multi-item / other", (29, 15)),
                        ("A_strict", "rejected a fitting product", (1, 7)), ("S_ranking", "ranked below the results looked at", (6, 12)), ("P_wording", "title uses another word", (0, 3)),
                        ("P_facts", "page does not state the fact", (47, 48)), ("U_undecidable", "undecidable", (5, 5))):
    check("5", f"table row: {label}", f"{e[0]} / {e[1]}", f"{cnt[('qwen', cause)]} / {cnt[('gpt_d0', cause)]}")
check("5", "agent's own doing, Qwen (41+66+29+1)", 137, sum(cnt[("qwen", c)] for c in ("A_effort", "A_wrongtype", "OTHER", "A_strict")))
check("5", "page-fact cases with no fitting product known", 65, sum(r["cause"] == "P_facts" and r["step"] == "no_fitting_known" for r in FC))
check("5", "different-kind cases with the right family (type word in the answer title)", "31 of 71", f"{sum(r['answer_title_has_type_word'] == '1' for r in FC if r['cause'] == 'A_wrongtype')} of {sum(r['cause'] == 'A_wrongtype' for r in FC)}")

# ---- local model's single-search misses with a different word in the shop's title
check("5", "Qwen A_effort rows with P_wording among alt_cause (paper: 14 of 41)", "14 of 41", f"{sum('P_wording' in r['alt_cause'].split('|') for r in FC if r['model'] == 'qwen' and r['cause'] == 'A_effort')} of {sum(r['model'] == 'qwen' and r['cause'] == 'A_effort' for r in FC)}")

# ---- search effort: share of searches that asked for 5 results (released summary of the post-freeze check)
SE = {r["group"]: r for r in read("post_freeze_checks/search_effort/summary.csv")}
check("F3", "Qwen asked for 5 results in (share of its searches)", "94%", f"{100 * float(SE['Qwen2.5-32B: all runs']['share_k5']):.0f}%")
check("fn 32", "quartiles from the check file, Qwen / GPT-5.5", "1 / 1 / 2 and 4 / 6 / 8", " / ".join(f"{float(SE['Qwen2.5-32B: all runs'][k]):g}" for k in ("searches_q1", "searches_median", "searches_q3")) + " and " + " / ".join(f"{float(SE['GPT-5.5 draw 0: all runs'][k]):g}" for k in ("searches_q1", "searches_median", "searches_q3")))

# ---- finding 4: where each model lost a fitting product (owner-review basis, replayed searches), and the frozen-basis counts
SC = {(r["stage"], r["model"], r["class"]): r for r in read("section_c_corrected.csv")}
check("F4", "GPT-5.5: fitting product in its own results in 16 of 27 cases", "16 of 27", f"{sum(int(SC[('r3', 'gpt_d0', c)]['new']) for c in ('retrieved_not_opened', 'opened_not_chosen', 'chosen_not_passing'))} of {SC[('r3', 'gpt_d0', 'never_retrieved')]['pairs']}")
check("F4", "GPT-5.5: 7 listed not opened, 7 opened and passed over, 2 chosen in a failing form", "7 / 7 / 2", f"{SC[('r3', 'gpt_d0', 'retrieved_not_opened')]['new']} / {SC[('r3', 'gpt_d0', 'opened_not_chosen')]['new']} / {SC[('r3', 'gpt_d0', 'chosen_not_passing')]['new']}")
check("F3", "Qwen: never in its search results in 42 of 48 cases", "42 of 48", f"{SC[('r3', 'qwen', 'never_retrieved')]['new']} of {SC[('r3', 'qwen', 'never_retrieved')]['pairs']}")

# ---- owner review (15 reviewed, 8 overturned, 7 pairs, 11 run outcomes)
OV = [r for r in read("owner_overrides_round3.csv") if r["new_outcome"] != "sensitivity_exclusion"]
check("6 review", "run outcomes changed by the owner review", 11, len(OV))
check("6 review", "pairs covered by the overturned verdicts", 7, len({(r["retailer"], r["intent_id"]) for r in OV}))

# ---- judge agreement with the owner on the 30 random rows
PR = {(r["model"] + r["draw"], r["shop"], r["request_hash"]): r for r in rows}
MK = [r for r in read("owner_marks.csv") if r["in_random_30"] == "y"]
def agree(col):
    k = 0
    for r in MK:
        m = r["model"]
        key = ("qwen0" if m == "qwen" else "gpt" + m[-1], r["retailer"][:-3], r["intent_id"])
        k += PR[key][col] == r["owner_verdict"]
    return k
check("F7", "random rows marked by the owner", 30, len(MK))
check("F7", "judge agreed with the owner at first", "24/30 (80%, 63–90%)", fmt(agree("outcome_first_pass"), len(MK)))
check("F7", "judge agreed with the owner after the re-judge", "28/30 (93%, 79–98%)", fmt(agree("outcome_judge"), len(MK)))

# ---- handoff and freshness
HO = read("handoff/handoff_checked_reduced.csv")
for m, name, e in (("qwen", "Qwen", (185, 185, "2 of 121", "1 of 182")), ("gpt", "GPT-5.5", (85, 85, "0 of 65", "0 of 84"))):
    pg = {}
    for r in HO:
        if r["model"] == m:
            pg.setdefault(r["page_key"], r)
    pages = list(pg.values())
    check("6 handoff", f"{name}: pages checked", e[0], len(pages))
    check("6 handoff", f"{name}: opened on the right product", e[1], sum(r["handoff_same_product"] == "y" for r in pages))
    known = [r for r in pages if r["saved_availability"] == "InStock" and r["live_visible_availability"] in ("in", "out")]
    check("6 handoff", f"{name}: out of stock live, saved as in stock", e[2], f"{sum(r['live_visible_availability'] == 'out' for r in known)} of {len(known)}")
    kp = [r for r in pages if r["price_changed_vs_saved"] in ("n", "y")]
    check("6 handoff", f"{name}: price changed", e[3], f"{sum(r['price_changed_vs_saved'] == 'y' for r in kp)} of {len(kp)}")

# ---- naming test
NT = read("naming_test/naming_test_pairs.csv")
cl = Counter(r["class"] for r in NT)
check("F6", "cases in the test", 11, len(NT))
check("F6", "helped / both pass / neither / made worse (the helped count of 3 includes the disputed Jo-Bagno 4298)", "3 / 5 / 3 / 0", f"{cl['fixed_helped']} / {cl['both_pass']} / {cl['neither']} / {cl['fixed_hurt']}")
d = {(r["shop"], r["request"]): r for r in NT}
check("F6", "Deghi cabin: recommended in 3/3 with the buyer's word, 1/3 without", "3/3 and 1/3", f"{d[('deghi', 'dd4c')]['pass_fixed']}/3 and {d[('deghi', 'dd4c')]['pass_original']}/3")
check("F6", "Jo-Bagno module: 2/3 with the buyer's word, 0/3 without", "2/3 and 0/3", f"{d[('jobagno', '1d5e')]['pass_fixed']}/3 and {d[('jobagno', '1d5e')]['pass_original']}/3")

# ---- spend
tot = defaultdict(float)
for r in read("spend/spend_log_experiment_window.csv"):
    kind = "gpt" if "gpt" in r["model_asked"] else "claude" if "claude" in r["model_asked"] else "other"
    tot[(kind, "naming test" if r["ts"] >= "2026-12-13" else "main")] += float(r["usd_list_price"])
check("2", "GPT-5.5 runs", "97.82", f"{tot[('gpt', 'main')]:.2f}")
check("2", "judge", "103.39", f"{tot[('claude', 'main')]:.2f}")
check("2/F6", "naming test (agent and judge, 13 December)", "10.68", f"{tot[('gpt', 'naming test')] + tot[('claude', 'naming test')]:.2f}")
check("2", "whole run at list prices", "211.89", f"{sum(tot.values()):.2f}")

# ---- section 3.1: shops and the audit sheet
SH = {r["shop"]: r for r in read("../setup/shops.csv")}
for shop, e in (("deghi", 21683), ("obi", 10396), ("iperceramica", 7619), ("inbagno", 7295), ("dwelli", 6595), ("jobagno", 2407), ("ikea", 897), ("bagnodistile", 642)):
    check("3.1", f"saved product records, {shop}", e, SH[shop]["records"])
check("3.1", "catalogue size ratio, largest to smallest: more than thirty", "True", int(SH["deghi"]["records"]) / int(SH["bagnodistile"]["records"]) > 30)
AU = read("judge_audit_sheet_reduced.csv")
check("3.1", "rows on the judge audit sheet", 47, len(AU))
check("3.1", "of which random / judge-filter disagreements (10 first-pass + 6 resolved by the re-judge) / audit finding", "30 / 16 / 1",
      f"{sum(r['why_in_sheet'].startswith('random') for r in AU)} / {sum(r['why_in_sheet'].startswith(('judge_filter', 'first_pass_disagreement')) for r in AU)} / {sum(r['why_in_sheet'].startswith('audit') for r in AU)}")
check("3.1", "opened a product the judge named and still declined or chose another (frozen)", 15, int(SC[("frozen", "qwen", "opened_not_chosen")]["new"]) + int(SC[("frozen", "gpt_d0", "opened_not_chosen")]["new"]))
for q in ("a", "b"):
    pass

# ---- numbers that cannot be recomputed from the release (listed, not skipped)
skip("3.1", "pilot: 10 of 19 answers passed every rule (53%, 32–73%), 18 requests at 4 shops", "10/19", "the pilot run is not part of this release (earlier data, other shops, other keys); its counts are in results/pilot_summary.md and are checked in results/paper_numbers.csv")
skip("3.1", "20 of 60 requests sealed by a seeded draw; three German translations corrected", "20 of 60", "the request list and the sealing seed are withheld with the requests (hashes in hashes/)")
skip("smaller facts", "1,334 of Dwelli's 6,595 pages give a price of 0 in their structured data", "1,334", "needs the saved catalogue records (withheld, hashes/records_sha256.txt)")
skip("smaller facts", "Deghi shows breadcrumb and specification table only after JavaScript", "-", "needs saved pages from two fetch methods (withheld)")
skip("5", "the 8 of 15 opened-and-declined cases rested on overturned verdicts", "8 of 15", "the owner's reading of each case is in results/owner_overrides_round3.csv; the count of 'rested on' is a judgement, not a field")
skip("3.1", "recall check miss rates per shop", "-", "see setup/shops.csv (copied from the crawl report); the 200 sampled URLs are withheld")

# ------------------------------------------------------------------------------ report
lines = ["# Recompute report: paper numbers against the released tables\n",
         "Produced by `analysis/recompute_headlines.py` from `results/per_run.csv` and `results/failure_classification/`. "
         f"{sum(c[4] == 'match' for c in CHECKS)} of {len(CHECKS)} checks match; {sum(c[4] == 'DIFFERENT' for c in CHECKS)} differ; {sum(c[4].startswith('NOT') for c in CHECKS)} not recomputable here.\n",
         "| paper section | quantity | paper | recomputed | status |", "|---|---|---|---|---|"]
lines += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in CHECKS]
(R / "recompute_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(l for l in lines[2:4]))
for c in CHECKS:
    if c[4] != "match":
        print(c)
sys.exit(1 if any(c[4] == "DIFFERENT" for c in CHECKS) else 0)
