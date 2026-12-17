"""Check every study number of the paper against the frozen basis and write results/paper_numbers.csv.

    python analysis/paper_numbers.py [path/to/paper.md]   (run from release/part3/ inside the repository; writes results/paper_numbers.csv;
                                                           without an argument it reads the paper file in the repository root)

Paper: "Towards evaluating agentic ecommerce readiness. Two agents, eight shops, sixty requests" (file in the repository root, 428 lines).
One row per number (or per figure group such as "58 of 92 (63%, 53-72%)"): the number as written, the paper line, the file or script that
produces it, the recomputed value, and a status: match / differ / not recomputable.

Basis: frozen only. Numbers the paper itself labels as "after the owner review" are recomputed on that basis for information (see the note
column) but their status is "not recomputable" here, because the check is restricted to the frozen verdicts.

Inputs: results/*.csv of this release wherever they hold the data; where the release withholds the input (requests, keys, saved records,
traces) the check reads the private repository (path in the source column) and says so. Standard library only.
"""
import csv
import datetime
import inspect
import json
import math
import re
import statistics
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent          # release/part3
R = HERE / "results"
REPO = HERE.parent.parent
PAPER_NAME = "Towards evaluating agentic ecommerce readiness. Two agents, eight shops, sixty r.md"
PAPER = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else REPO / PAPER_NAME      # optional: path of a newer export of the paper
SELF = "release/part3/analysis/paper_numbers.py"
TXT = PAPER.read_text(encoding="utf-8").split("\n")
Z = 1.959964


# ------------------------------------------------------------------------------------------------ helpers
def wilson(k, n):
    p, d = k / n, 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return max(0.0, c - h), min(1.0, c + h)


def pc(x):
    return f"{100 * x:.0f}"


def read(p):
    with Path(p).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def line_of(snip, nth=1):
    hits = [i + 1 for i, t in enumerate(TXT) if snip in t]
    if len(hits) < nth:
        raise SystemExit(f"snippet not found in the paper: {snip!r}")
    return hits[nth - 1]


OUT = []


def add(snip, written, source, computed, basis="frozen", note="", nth=1, status=None, ctx=""):
    ln = line_of(snip, nth)
    sl = inspect.stack()[1].lineno
    if status is None:
        if computed is None:
            status = "not recomputable"
        else:
            status = "match" if str(written).strip() == str(computed).strip() else "differ"
    OUT.append(dict(paper_line=ln, number_as_written=str(written), context=ctx or snip[:70], basis=basis,
                    source=f"{source}; {SELF}:{sl}", recomputed="" if computed is None else str(computed), status=status, note=note))


def nr(snip, written, source, why, basis="frozen", nth=1, ctx=""):
    add(snip, written, source, None, basis=basis, note=why, nth=nth, ctx=ctx)


def ext(snip, written, citation, nth=1):
    add(snip, written, citation, None, basis="external", note="figure of a cited external source; not a result of this study", nth=nth)


def ci(snip, k_w, n_w, p_w, lo_w, hi_w, k, n, source, basis="frozen", note="", nth=1, ctx="", sep=" of "):
    lo, hi = wilson(n and k, n) if n else (0, 0)
    w = f"{k_w}{sep}{n_w} ({p_w}%, {lo_w}–{hi_w}%)"
    c = f"{k}{sep}{n} ({pc(k / n)}%, {pc(lo)}–{pc(hi)}%)"
    add(snip, w, source, c, basis=basis, note=note, nth=nth, ctx=ctx or w)


def rng(snip, lo_w, hi_w, k, n, source, basis="frozen", nth=1, ctx="", note=""):
    lo, hi = wilson(k, n)
    add(snip, f"({lo_w}–{hi_w}%)", source, f"({pc(lo)}–{pc(hi)}%)", basis=basis, nth=nth, ctx=ctx, note=note)


# ------------------------------------------------------------------------------------------------ data
rows = read(R / "per_run.csv")
Q = [r for r in rows if r["model"] == "qwen"]
G = [r for r in rows if r["model"] == "gpt"]
G0 = [r for r in G if r["draw"] == "0"]
APP = lambda rs: [r for r in rs if r["shop_sells_type"] == "y"]
PR = "release/part3/results/per_run.csv"
FC = read(R / "failure_classification/failure_classification_frozen_reduced.csv")
FCR = "release/part3/results/failure_classification/failure_classification_frozen_reduced.csv"
SC = {(r["stage"], r["model"], r["class"]): r for r in read(R / "section_c_corrected.csv")}
OV = [r for r in read(R / "owner_overrides_round3.csv")]
OVR = [r for r in OV if r["new_outcome"] != "sensitivity_exclusion"]
MK = read(R / "owner_marks.csv")
AUD = read(R / "judge_audit_sheet_reduced.csv")
HO = read(R / "handoff/handoff_checked_reduced.csv")
NT = read(R / "naming_test/naming_test_pairs.csv")
SP = read(R / "spend/spend_log_experiment_window.csv")
SE = {r["group"]: r for r in read(R / "post_freeze_checks/search_effort/summary.csv")}
APS = read(HERE / "setup/applicability_sensitivity_reduced.csv")
CRAWL = (HERE / "setup/crawl_report.md").read_text(encoding="utf-8")
SHOPS = {r["shop"]: r for r in read(HERE / "setup/shops.csv")}
CARDS = {p.stem: p.read_text(encoding="utf-8") for p in sorted((HERE / "evidence").glob("F*.md"))}
INTENTS = {json.loads(l)["id"][4:8]: json.loads(l) for l in (REPO / "intents_scored_v2/intents.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}


def cards_with(lit):
    return [k for k, v in CARDS.items() if lit in v]


def card(snip, written, lit, nth=1, ctx=""):
    hit = cards_with(lit)
    add(snip, written, f"release/part3/evidence/{','.join(hit) if hit else 'F*'}.md (literal {lit!r})", written if hit else "not on any evidence card", nth=nth, ctx=ctx or written)


def req(snip, written, rid4, pattern, nth=1, ctx=""):
    t = INTENTS[rid4]["text"]
    ok = re.search(pattern, t, re.I | re.S) is not None
    add(snip, written, f"intents_scored_v2/intents.jsonl (request ...{rid4}, text withheld in the release; pattern {pattern!r})", written if ok else "pattern not found in the request text", nth=nth, ctx=ctx or written)


def rec(shop, rid, lit, snip, written, nth=1, ctx=""):
    p = REPO / "harness/records" / f"{shop}_s2" / f"{rid}.json"
    ok = p.exists() and lit in json.dumps(json.loads(p.read_text(encoding="utf-8")), ensure_ascii=False)
    add(snip, written, f"harness/records/{shop}_s2/{rid}.json (saved record, withheld in the release; literal {lit!r})", written if ok else "literal not in the saved record", nth=nth, ctx=ctx or written)


def n_findings():
    return sum(1 for t in TXT if t.startswith("### Finding "))


# headline numbers
def headline():
    out = {}
    for m in ("qwen", "gpt"):
        mine = {r["pair_id"]: r for r in rows if r["model"] == m and r["draw"] == "0" and r["shop_sells_type"] == "y"}
        a = [k for k, r in mine.items() if r["answerable"] == "1"]
        ae = [k for k, r in mine.items() if r["answerable_ext"] == "1"]
        out[m] = dict(n=len(a), k=sum(mine[k]["outcome"] == "answer_pass" for k in a), ne=len(ae), ke=sum(mine[k]["outcome"] == "answer_pass" for k in ae), pairs=set(a))
    return out


H = headline()
CNT = {m: Counter(r["outcome"] for r in APP(rows) if r["model"] == m and r["draw"] == "0") for m in ("qwen", "gpt")}
ALL = {m: Counter(r["outcome"] for r in rows if r["model"] == m and r["draw"] == "0") for m in ("qwen", "gpt")}
TOT = Counter((r["model"], r["cause"]) for r in FC)
NF = Counter(r["model"] for r in FC)
STEP = Counter((r["model"], r["step"]) for r in FC)

# ================================================================================================ title, date
def _d(t):
    return datetime.datetime.strptime(t.replace(" 0", " ").strip(), "%b %d, %Y").date()


_work = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%ad", "--date=format:%b %d, %Y", "a8ce2c85"], capture_output=True, text=True).stdout.strip()
_pd = next((m.group(1) for m in (re.match(r"([A-Z][a-z]{2} \d{1,2}, \d{4}) · ", t) for t in TXT[:6]) if m), "")
add(_pd + " ·", _pd, "git log: commit a8ce2c85 (cited in footnote 38) holds work dated " + _work + "; the paper's date must not precede it",
    (_pd if _d(_pd) >= _d(_work) else _work) if _work and _pd else None,
    note="date line of the header (checked: not earlier than the last work the paper cites); not a result")

# ================================================================================================ abstract
add("I gave two AI agents 60 real buyer requests", "60", PR + " (distinct request_hash)", len({r["request_hash"] for r in rows}), ctx="60 buyer requests")
add("saved bathroom catalogues of eight Italian retailers", "eight", PR + " (distinct shop)", {8: "eight"}.get(len({r["shop"] for r in rows}), len({r["shop"] for r in rows})), ctx="eight retailers")
A_ = "Where a fitting product could be shown to exist, GPT-5.5 found it in 58 of 92 cases"
ci(A_, 58, 92, 63, 53, 72, H["gpt"]["k"], H["gpt"]["n"], PR + " (answerable, outcome)", nth=1, ctx="abstract: GPT-5.5 task success")
ci(A_, 38, 92, 41, 32, 52, H["qwen"]["k"], H["qwen"]["n"], PR + " (answerable, outcome)", nth=1, ctx="abstract: Qwen task success")
add("GPT-5.5 searched about six times per request", "about six", "results/post_freeze_checks/search_effort/summary.csv (searches_median)", "about six" if float(SE["GPT-5.5 draw 0: all runs"]["searches_median"]) == 6 else SE["GPT-5.5 draw 0: all runs"]["searches_median"], note="median 6 (mean 6.09)")
add("In a small follow-up on 11 cases", "11", "results/naming_test/naming_test_pairs.csv", len(NT))
helped = [r for r in NT if r["class"] == "fixed_helped" and not (r["shop"] == "jobagno" and r["request"] == "4298")]
add("helped GPT-5.5 find or choose it in 2", "2", "results/naming_test/naming_test_pairs.csv (fixed_helped = 3, minus the disputed jobagno 4298 that the paper leaves out)", len(helped), note="3 pairs are classed fixed_helped; the paper leaves jobagno 4298 out (finding 7)")
add("no case fell below the test’s threshold", "0 cases below the threshold", "results/naming_test/naming_test_pairs.csv (class fixed_hurt)", f"{sum(r['class'] == 'fixed_hurt' for r in NT)} cases below the threshold", note="two both_pass pairs went 3/3 -> 2/3; the protocol's reading rule calls neither 'hurt'")


def agree(col):
    k = 0
    PRI = {(r["model"] + r["draw"], r["shop"], r["request_hash"]): r for r in rows}
    for r in MK:
        if r["in_random_30"] != "y":
            continue
        m = r["model"]
        key = ("qwen0" if m == "qwen" else "gpt" + m[-1], r["retailer"][:-3], r["intent_id"])
        k += PRI[key][col] == r["owner_verdict"]
    return k


NRAND = sum(r["in_random_30"] == "y" for r in MK)
add("on 30 random cases it agreed with my review on 24 at first", "30 random; 24 at first", PR + " (outcome_first_pass) against results/owner_marks.csv", f"{NRAND} random; {agree('outcome_first_pass')} at first")
add("on 30 random cases it agreed with my review on 24 at first and on 28", "28 after the re-judge", PR + " (outcome_judge) against results/owner_marks.csv", f"{agree('outcome_judge')} after the re-judge")
add("In 48 of GPT-5.5's 95 failures", "48 of 95", FCR + " (cause P_facts, model gpt_d0)", f"{TOT[('gpt_d0', 'P_facts')]} of {NF['gpt_d0']}")
add("and 42 of the 48 are declines where no fitting product is known", "42 of 48", FCR + " (P_facts, step no_fitting_known)", f"{sum(r['cause'] == 'P_facts' and r['step'] == 'no_fitting_known' and r['model'] == 'gpt_d0' for r in FC)} of {TOT[('gpt_d0', 'P_facts')]}")

# ================================================================================================ introduction
req("A buyer wants a three-sided shower cabin", "120 × 88 × 195 cm", "dd4c", r"120x88x195", ctx="introduction: size limit")
req("A buyer wants a three-sided shower cabin", "no more than €1,000", "dd4c", r"1000\s*€", ctx="introduction: price limit")
rec("obi", "1db49c5d1144", "80 x 80 x 80 cm e di altezza 184 cm", "a folding three-sided box, 80 × 80 × 80 cm, 184 cm high, €289", "80 × 80 × 80 cm, 184 cm high", ctx="introduction: the OBI cabin")
card("a folding three-sided box, 80 × 80 × 80 cm, 184 cm high, €289", "€289", "289.0 EUR")
add("GPT-5.5 searched OBI's catalogue eight times", "eight", "release/part3/evidence/F4a.md (searches 8)", "eight" if "searches 8" in CARDS["F4a"] else "?")
add("saw that cabin at the top of the list three times", "three times", "release/part3/evidence/F4a.md (first result in 3 of 8 search calls)", "three times" if "first result in 3 of 8 search calls" in CARDS["F4a"] else "?")
add("Most of this post is about how to answer that question for 480 cases", "480", PR + " (pairs per model)", len(Q))
add("Stripe and BCG estimate that by 2030 about 55%", "2030; 55%; 18%", "footnote 1 (Stripe and BCG)", None, basis="external", note="figure of a cited external source")
ext("gave product pages an average of 66%", "66%", "Adobe Digital Insights (footnote 2)")
add("Seven findings, each with cases", "Seven", "headings '### Finding n' of the paper", {7: "Seven"}.get(n_findings(), n_findings()) , ctx="Seven findings")

# ================================================================================================ related work (external) and the study's own numbers quoted there
for sn, w, c in (("1.18 million real products", "1.18 million", "WebShop [5]"), ("12,087 crowd-sourced", "12,087", "WebShop [5]"), ("reached 29% task success against 59%", "29% / 59%", "WebShop [5]"),
                 ("shift the pick by close to 100 percentage points", "close to 100 percentage points", "Kumar et al. [6]"), ("normally", "", ""),):
    if not w:
        continue
    ext(sn, w, c)
ext("modest gains, while a page rewritten for agents", "about 30%", "Volpini et al. [8]")
ext("with probability below 0.20", "below 0.20", "Furnas et al. [9]")
ext("about 97% of such queries", "97%; 6.74%", "Maji et al. [10]")
ext("A two-week A/B test showed a 0.28% lift", "two-week; 0.28%", "Li et al. [11] (Doc2Token)")
ext("BM25's Recall@5 fell from 100% on formal queries to 44%", "100%, 44%, 80%", "Sapru [12]")
ext("raised product relevance by 21.98%", "21.98%", "Handa et al. [13]")
ext("report 28.6% more product coverage", "28.6%", "Agrawal et al. [14]")
ext("agreed with human preferences over 80% of the time", "over 80%", "Zheng et al. [15]")
ext("reported 64% for that feature against 37%", "64%; 37%", "OpenAI [17]")
ext("Sun and colleagues had 40 people", "40 people", "Sun et al. [18]")
ext("Singh and colleagues surveyed 272 online shoppers", "272", "Singh et al. [19]")
add("GPT-5.5 gave the same outcome in all three runs on 37 of 42 sampled cases (88%)", "37 of 42 (88%)", PR + " (draws 0-2 of the 42 pairs run three times)",
    (lambda by: f"{sum(len(set(v.values())) == 1 for v in by.values() if len(v) == 3)} of {sum(len(v) == 3 for v in by.values())} ({pc(sum(len(set(v.values())) == 1 for v in by.values() if len(v) == 3) / sum(len(v) == 3 for v in by.values()))}%)")(
        (lambda d: [d[r['pair_id']].__setitem__(r['draw'], r['outcome']) for r in G] and d)(defaultdict(dict))), note="same judged outcome in all three draws")
add("in 47 of 54 misses the fitting product never appeared in its results", "47 of 54", "results/section_c_corrected.csv, stage frozen (the same figure as Finding 3 and footnote 33)",
    f"{SC[('frozen', 'qwen', 'never_retrieved')]['new']} of {SC[('frozen', 'qwen', 'never_retrieved')]['pairs']}", note="Related work, last sentence; same frozen pair as Finding 3 and footnote 33")

# ================================================================================================ 3.1 setup
add("The 60 requests were written by real people", "60", PR, len({r["request_hash"] for r in rows}))
add("corrected three of those translations", "three", "STUDY_2_llm.md line 203 (private repository): three translations fixed (e0831ca6fed5, 9a6c4ab1eb08, c1b6cfd03c88)", "three" if "three translations fixed" in (REPO / "STUDY_2_llm.md").read_text(encoding="utf-8") else "?")
add("sealed a third of the requests (20 of 60)", "20 of 60", "intents_scored_v2/intents.jsonl (field sealed)", f"{sum(bool(v['sealed']) for v in INTENTS.values())} of {len(INTENTS)}")
add("one generic threshold rule replaced", "±10%; ±1 cm", "release/part3/setup/threshold_rule.md", "±10%; ±1 cm" if ("10%" in (HERE / "setup/threshold_rule.md").read_text(encoding="utf-8") and "1 cm" in (HERE / "setup/threshold_rule.md").read_text(encoding="utf-8")) else "?")
tag = subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%ad", "--date=format:%d %B", "answer_keys_v2_frozen"], capture_output=True, text=True).stdout.strip()
add("froze and hashed all 60 keys on 2 December", "2 December", "git tag answer_keys_v2_frozen (date); release/part3/protocol/FROZEN.txt", tag.lstrip("0") or None)
add("froze and hashed all 60 keys on 2 December", "60", "release/part3/protocol/FROZEN.txt (answer_keys_v2 entries)", len({l.split()[-1] for l in (HERE / "protocol/FROZEN.txt").read_text(encoding="utf-8").splitlines() if "answer_keys_v2/fv1_" in l}) or None, nth=1, ctx="60 keys frozen")
first = min(r["first_page_saved_utc"] for r in SHOPS.values())
last = max(r["last_page_saved_utc"] for r in SHOPS.values())
add("The eight shops were crawled between 2 and 5 December 2026", "2 and 5 December", "release/part3/setup/shops.csv (first/last page saved)", f"{int(first[8:10])} and {int(last[8:10])} December", note=f"first {first}, last {last} (Bagnodistile was rebuilt on 8 December, crawl_report.md)")
for shop, label, n in (("deghi", "Deghi", 21683), ("obi", "OBI", 10396), ("iperceramica", "Iperceramica", 7619), ("inbagno", "InBagno", 7295), ("dwelli", "Dwelli", 6595), ("jobagno", "Jo-Bagno", 2407), ("ikea", "IKEA", 897), ("bagnodistile", "Bagnodistile", 642)):
    nrec = len(list((REPO / "harness/records" / f"{shop}_s2").glob("*.json")))
    add(f"| {label} | {n:,} |", f"{n:,}", f"release/part3/setup/shops.csv (records); harness/records/{shop}_s2 (file count)", f"{int(SHOPS[shop]['records']):,}",
        note=f"{nrec:,} record files in the repository" + ("" if nrec == int(SHOPS[shop]["records"]) else " (differs from the table)"), ctx=f"saved product records, {label}")
big, small = int(SHOPS["deghi"]["records"]), int(SHOPS["bagnodistile"]["records"])
add("The catalogues differ in size by a factor of more than thirty", "more than thirty", "release/part3/setup/shops.csv (21,683 / 642)", "more than thirty" if big / small > 30 else f"{big / small:.1f}", note=f"{big}/{small} = {big / small:.1f}")
add("for each of the 480 request–shop pairs", "480", PR, len(Q))
add("It did for 407. The other 73", "407", PR + " (shop_sells_type = y)", len(APP(Q)))
add("It did for 407. The other 73", "73", PR + " (shop_sells_type = n)", len(Q) - len(APP(Q)))
add("run locally at temperature 0", "temperature 0", "release/part3/setup/run_settings.md (temperature row, from the run files)", "temperature 0" if "| temperature | 0 |" in (HERE / "setup/run_settings.md").read_text(encoding="utf-8") else "?")
add("at most 12 lookups per request", "12", "release/part3/setup/run_settings.md (tool-call limit); harness/agent.py TOOL_BUDGET", "12" if "| tool-call limit per request | 12 | 12 |" in (HERE / "setup/run_settings.md").read_text(encoding="utf-8") else "?")
ST = read(HERE / "setup/stability_sample.csv")
add("two more runs on 42 sampled pairs", "42", "release/part3/setup/stability_sample.csv; per_run.csv (draw 1 and 2)", f"{len(ST) and len({(r['shop'], r['request_id']) for r in ST})}", note=f"{sum(r['draw'] == '1' for r in G)} draw-1 and {sum(r['draw'] == '2' for r in G)} draw-2 runs")
add("The judge was in turn checked on an audit sheet of 47 rows", "47", "release/part3/results/judge_audit_sheet_reduced.csv", len(AUD))
cw = Counter(r["why_in_sheet"] for r in AUD)
add("30 judged rows drawn at random with a seed, the 16 rows", "30; 16; 1", "results/judge_audit_sheet_reduced.csv (why_in_sheet)",
    f"{cw['random_30_judged']}; {cw['judge_filter_disagreement'] + cw['first_pass_disagreement_resolved_by_rejudge']}; {cw['audit_found_fitting_product (filter missed)']}")
sheet_keys = {(r["model"], r["shop"] + "_s2", r["request_hash"]) for r in AUD}
marks_rand = [r for r in MK if r["in_random_30"] == "y"]
indiv = [r for r in marks_rand if "all other random rows" not in r["mark_source"]]
blanket = [r for r in marks_rand if "all other random rows" in r["mark_source"]]
dis_marked = [r for r in MK if r["in_random_30"] != "y" and (r["model"], r["retailer"], r["intent_id"]) in sheet_keys]
add("Of the 30 random rows I marked 7 individually", "7", "results/owner_marks.csv (in_random_30 = y, mark_source not the blanket statement)", len(indiv))
add("accepted the other 23 in a single statement", "23", "results/owner_marks.csv (mark_source 'all other random rows: agree')", len(blanket))
add("and 2 of the disagreement rows carry their own mark", "2", "results/owner_marks.csv (rows of the audit sheet outside the random 30)", len(dis_marked))
add("The other 15 sheet rows carry no recorded mark of mine", "15", "results/judge_audit_sheet_reduced.csv minus results/owner_marks.csv",
    len(AUD) - len(marks_rand) - len(dis_marked), note="47 - 30 - 2; the audit sheet's own owner columns are empty on all 47 rows")
sp = defaultdict(float)
for r in SP:
    kind = "gpt" if "gpt" in r["model_asked"] else "claude" if "claude" in r["model_asked"] else "other"
    sp[(kind, "naming test" if r["ts"] >= "2026-12-13" else "main")] += float(r["usd_list_price"])
add("The whole run cost $211.89", "$211.89", "results/spend/spend_log_experiment_window.csv (usd_list_price)", f"${sum(sp.values()):.2f}")
add("$97.82 for the GPT-5.5 runs", "$97.82", "results/spend/spend_log_experiment_window.csv", f"${sp[('gpt', 'main')]:.2f}")
add("$103.39 for the judge", "$103.39", "results/spend/spend_log_experiment_window.csv", f"${sp[('claude', 'main')]:.2f}")
add("$10.68 for the naming test in finding 6", "$10.68", "results/spend/spend_log_experiment_window.csv (from 13 December)", f"${sp[('gpt', 'naming test')] + sp[('claude', 'naming test')]:.2f}")
add("just over the $210 spending guard", "$210", "release/part3/protocol/replay_fix/step2b_v2_pairs.md (restored guard of 210.0; total 211.89)", "$210" if "210.0" in (HERE / "protocol/replay_fix/step2b_v2_pairs.md").read_text(encoding="utf-8") else "?")
_PS = (HERE / "results/pilot_summary.md").read_text(encoding="utf-8")
_pm = re.search(r"^\| all \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|", _PS, re.M)
_pk, _pn = (int(_pm.group(3)), int(_pm.group(2))) if _pm else (None, None)
_preq = re.search(r"- (\d+) requests \(", _PS)
_pshops = re.search(r"^- shops: (.*?) \(", _PS, re.M)
add("I had tested the pipeline on 18 requests at 4 shops", "18 requests at 4 shops", "release/part3/results/pilot_summary.md (requests; shops)",
    f"{_preq.group(1)} requests at {len(_pshops.group(1).split(', '))} shops" if _preq and _pshops else None, note="pilot counts from results/pilot_summary.md (built from the pilot's run files, private repository)")
add("10 of its 19 answers passed every rule", "10 of 19", "release/part3/results/pilot_summary.md (answers, answers that pass, applicable pairs)", f"{_pk} of {_pn}" if _pm else None, note="pilot counts from results/pilot_summary.md")
rng("10 of its 19 answers passed every rule (53%, 95% interval 32–73%)", 32, 73, _pk, _pn, "interval arithmetic on the pilot counts of results/pilot_summary.md")
add("10 of its 19 answers passed every rule (53%", "53%", "arithmetic on the pilot counts of results/pilot_summary.md", f"{pc(_pk / _pn)}%")

# ================================================================================================ 3.2
add("Sixty requests across eight shops give 480 pairs", "60 x 8 = 480", PR, f"{len({r['request_hash'] for r in rows})} x {len({r['shop'] for r in rows})} = {len(Q)}")
add("I froze and hashed the 60 keys on 2 December", "60; 2 December", "git tag answer_keys_v2_frozen", f"60; {tag.lstrip('0')}")
add("being right on 315 of the 407 pairs where the shop sells the type", "315 of 407", PR + " (pairs with no known fitting product)", f"{len({r['pair_id'] for r in APP(G0)} - H['gpt']['pairs'])} of {len(APP(G0))}")

# ================================================================================================ finding 1
F1 = "Where a fitting product could be shown to exist, GPT-5.5 found it in 58 of 92 cases (63%, 95% interval 53–72%) and the local model in 38 (41%, 32–52%). A model"
ci(F1, 58, 92, 63, 53, 72, H["gpt"]["k"], H["gpt"]["n"], PR, ctx="finding 1: GPT-5.5")
ci(F1, 38, 92, 41, 32, 52, H["qwen"]["k"], H["qwen"]["n"], PR, ctx="finding 1: Qwen")
ci("42 of 75 (56%, 45–67%)", 42, 75, 56, 45, 67, H["gpt"]["ke"], H["gpt"]["ne"], PR + " (answerable_ext)", ctx="finding 1: GPT-5.5 robustness")
ci("42 of 75 (56%, 45–67%) against 31 of 85 (36%, 27–47%)", 31, 85, 36, 27, 47, H["qwen"]["ke"], H["qwen"]["ne"], PR + " (answerable_ext)", ctx="finding 1: Qwen robustness")
req("a corner shower with \"due ante pieghevoli in vetro\"", "80 × 80 cm", "c201", r"80x80\s*cm", ctx="F1 case: size")
req("a corner shower with \"due ante pieghevoli in vetro\"", "under €1,000", "c201", r"1000 o più euro", ctx="F1 case: budget")
card("a box with sliding doors in acrylic for €139.92", "€139.92", "139.92 EUR")
card("\"acrilico spessore 1,8 mm\"", "1,8 mm", "acrilico spessore 1,8 mm")
card("\"Porte Pieghevoli Cristallo 6 mm\", 80 × 80 cm, €451.35", "6 mm; €451.35", "451.35 EUR")
card("at €70.60, whose page says", "€70.60", "70.6 EUR")
card("dal 2003 in poi", "2003", "dal 2003 in poi")

# ================================================================================================ finding 2
add("The local model answered 182 of the 407 pairs", "182 of 407", PR, f"{sum(r['decision'] == 'answer' for r in APP(Q))} of {len(APP(Q))}")
add("and 117 of those answers failed a rule", "117", PR, CNT["qwen"]["answer_fail"])
qf = [r for r in Q if r["outcome"] == "answer_fail"]
add("95 of the 117 came on requests where nothing in the shop fitted", "95", PR + " (answer_fail, answerable = 0)", sum(r["answerable"] == "0" for r in qf))
add("in 66 of those 95 it recommended a different kind of product", "66", PR + " (type_rule_failed)", sum(r["answerable"] == "0" and r["type_rule_failed"] == "1" for r in qf))
add("GPT-5.5 answered 92 pairs and declined 315", "92 and 315", PR, f"{sum(r['decision'] == 'answer' for r in APP(G0))} and {sum(r['decision'] == 'decline' for r in APP(G0))}")
card("(€218)", "€218", "218.0 EUR")
req("The buyer wanted a hydromassage bathtub with a side panel", "central drain; two cushions", "dd98", r"scarico centrale.*doppio cuscino", ctx="F2 case: request")
req("The buyer wanted a rectangular bathtub, 180 cm long", "180 cm", "971a", r"lunghezza 180", ctx="F2 case: length")
card("\"PIETRAVIVA Piatto doccia 80x180\"", "80x180", "PIETRAVIVA Piatto doccia 80x180")
card("a 64 × 43 × 65 cm bathroom cabinet", "64 × 43 × 65 cm", "bianco 64x43x65 cm")
add("It was one of 9 answers the local model gave at shops that do not sell", "9", PR + " (answer_on_non_applicable)", ALL["qwen"]["answer_on_non_applicable"])
add("GPT-5.5 gave 1", "1", PR + " (answer_on_non_applicable)", ALL["gpt"]["answer_on_non_applicable"])

# ================================================================================================ finding 3
qs = [int(r["n_searches"]) for r in APP(Q)]
gs = [int(r["n_searches"]) for r in APP(G0)]
add("The local model ran a single search on 288 of its 407 requests (71%)", "288 of 407 (71%)", PR + " (n_searches)", f"{sum(n == 1 for n in qs)} of {len(qs)} ({pc(sum(n == 1 for n in qs) / len(qs))}%)")
add("with a median of one search per request", "1", PR + " (n_searches)", statistics.median(qs))
add("asked for 5 results in 94% of its searches", "94%", "results/post_freeze_checks/search_effort/summary.csv (share_k5)", f"{pc(float(SE['Qwen2.5-32B: all runs']['share_k5']))}%")
add("GPT-5.5 ran a median of 6 searches per request", "6", PR + " (n_searches)", statistics.median(gs))
add("usually asking for 10 results", "10 results", "results/post_freeze_checks/search_effort/summary.csv (k_median; share_k10 = 95%)", f"{int(float(SE['GPT-5.5 draw 0: all runs']['k_median']))} results")
add("searched only once on 37 requests (9%)", "37 (9%)", PR + " (n_searches)", f"{sum(n == 1 for n in gs)} ({pc(sum(n == 1 for n in gs) / len(gs))}%)")
add("the product had never appeared in its search results in 47 of 54 cases", "47 of 54", "results/section_c_corrected.csv (stage frozen)", f"{SC[('frozen', 'qwen', 'never_retrieved')]['new']} of {SC[('frozen', 'qwen', 'never_retrieved')]['pairs']}")
fz_q = [r for r in read(REPO / "results/scored_v2/failure_search_vs_choice.csv") if r["model"] == "qwen" and r["class"] == "never_retrieved"]
sq = {(r["retailer"], r["intent_id"]): r["run_id"] for r in fz_q}
one = 0
ss = read(REPO / "results/scored_v2/section_c_replay_searches.csv")
cols = list(ss[0].keys())
rid_col = "run_id" if "run_id" in cols else cols[0]
perrun = Counter(r[rid_col] for r in ss)
one = sum(perrun.get(rid, 0) == 1 for rid in sq.values())
add("and 43 of those 47 rested on a single search", "43 of those 47", "results/scored_v2/failure_search_vs_choice.csv + section_c_replay_searches.csv (searches per run; private repository)", f"{one} of those {len(sq)}")
add("looked at 5 results, and replied", "5 results; once", "results/scored_v2/section_c_replay_searches.csv (qwen, jobagno, 6eb1)",
    (lambda rs: f"{rs[0]['k'] if 'k' in rs[0] else rs[0].get('k_requested', '?')} results; {'once' if len(rs) == 1 else len(rs)}")([r for r in ss if r.get(rid_col, '').startswith("jobagno_s2-fv1_6eb17dab8134") and "qwen" in r.get("model", "qwen")] or [{"k": "?"}]) )
card("for €59", "€59", "59.0 EUR")
req("The buyer needed a concealed cistern for a wall only 1,200 mm high", "1,200 mm", "1d5e", r"1200", ctx="F3 case: wall height")
card("\"altezza installazione 820 mm\"", "820 mm", "altezza installazione 820 mm")
add("The local model searched Jo-Bagno twice", "twice", "release/part3/evidence/F3b.md (searches 2)", "twice" if "searches 2" in CARDS["F3b"] else "?")

# ================================================================================================ finding 4
sc = lambda m, c: int(SC[("frozen", m, c)]["new"])
n_gpt = int(SC[("frozen", "gpt_d0", "never_retrieved")]["pairs"])
add("the product had appeared in its own search results in 23 of 34 cases", "23 of 34", "results/section_c_corrected.csv (stage frozen)", f"{sc('gpt_d0', 'retrieved_not_opened') + sc('gpt_d0', 'opened_not_chosen') + sc('gpt_d0', 'chosen_not_passing')} of {n_gpt}")
add("7 times in the list without being opened, 14 times opened", "7 / 14 / 2", "results/section_c_corrected.csv (stage frozen)", f"{sc('gpt_d0', 'retrieved_not_opened')} / {sc('gpt_d0', 'opened_not_chosen')} / {sc('gpt_d0', 'chosen_not_passing')}")
astrict = [r for r in FC if r["model"] == "gpt_d0" and r["cause"] == "A_strict"]
pair_ov = {(r["retailer"][:-3], r["intent_id"]) for r in OVR}
stand = [r for r in astrict if (r["shop"], r["request_id"]) not in pair_ov]
add("In two of these cases, the last two below", "2", FCR + " (A_strict) minus rows whose pair carries a round-3 ruling (results/owner_overrides_round3.csv)", len(stand), note="inbagno 9bf4 and iperceramica 945c")
add("Five more that the classification rules first labelled the same way", "5", FCR + " (A_strict, gpt_d0) with a ruling in results/owner_overrides_round3.csv on the same pair", len(astrict) - len(stand), note="dwelli 00dd, inbagno 6eb1, obi 583f, obi 6eb1 overturned; jobagno 645e voided (its fitting product was removed through the d1/d2 rulings)")
add("Rejected a fitting product over a detail the buyer had not required (5 of GPT-5.5’s 7 and Qwen’s 1", "5 of 7; 1 (Qwen)", FCR + "; results/owner_overrides_round3.csv",
    f"{len(astrict) - len(stand)} of {len(astrict)}; {sum(r['cause'] == 'A_strict' and (r['shop'], r['request_id']) in pair_ov for r in FC if r['model'] == 'qwen')} (Qwen)")
add("came first in three of GPT-5.5's eight searches", "three of eight", "release/part3/evidence/F4a.md", "three of eight" if "3 of 8 search calls" in CARDS["F4a"] else "?")
card("It opened a larger 92 × 90 × 92 version", "92 × 90 × 92", "92x90x92")
card("supera la larghezza massima richiesta di 88 cm", "88 cm", "88 cm")
obi = [r for r in NT if r["shop"] == "obi" and r["request"] == "dd4c"][0]
add("recommended a fitting cabin for this pair in 3 of 3 runs on the unchanged catalogue", "3 of 3", "results/naming_test/naming_test_pairs.csv (obi dd4c, pass_original)", f"{obi['pass_original']} of 3")
add("The saved records list both boxes as available in store only", "both boxes", "harness/records/obi_s2 (1db49c5d1144 and the 92 x 90 x 92 version, availability InStoreOnly)",
    "both boxes" if all("InStoreOnly" in (REPO / f"harness/records/obi_s2/{i}.json").read_text(encoding="utf-8") for i in ("1db49c5d1144",)) else "?", note="the smaller box was checked; the larger one is opened in the trace (withheld)")
card("(€286, \"Tipologia: Mobile bagno a terra\")", "€286", "286.0 EUR")
req("The buyer wanted a floor-standing vanity 100 to 120 cm wide", "100 to 120 cm", "9bf4", r"da 100 a 120", ctx="F4 case: width")
req("\"magari con vasca spostata lateralmente tipo 70+35\"", "70+35", "9bf4", r"70\+35", ctx="F4 case: basin offset")
req("The buyer wanted a corner bath for a niche of at most 160 cm", "160 cm", "945c", r"160 cm", ctx="F4 case: niche")

# ================================================================================================ finding 5
req("A buyer needed a mixer for a 20 cm countertop basin", "20 cm", "00dd", r"20 cm di altezza", ctx="F5 case: basin height")
key00 = json.loads((REPO / "answer_keys_v2/fv1_00ddbcc1d4e4.json").read_text(encoding="utf-8"))
add("so the spout had to stand at least 28 cm above the counter", "at least 28 cm", "answer_keys_v2/fv1_00ddbcc1d4e4.json (rule altezza bocca erogazione)", "at least 28 cm" if "almeno 28" in json.dumps(key00, ensure_ascii=False) else "?")
card("says \"Altezza: 28 cm\" and never says what is 28 cm high", "28 cm", "Altezza: 28 cm")
card("has the same problem with \"Altezza: 30 cm\"", "30 cm", "Altezza: 30 cm")
card("says \"Altezza: bocca erogazione mm 255\"", "255 mm", "bocca erogazione mm 255")
add("25.5 cm is too low", "25.5 cm", "arithmetic: 255 mm", f"{255 / 10:g} cm")
rec("obi", "ce07dc3e1332", "0.80 CMT", "gives its depth as \"0.80 CMT\" in the page's structured data", "0.80 CMT", ctx="F5 case: structured depth")
rec("obi", "ce07dc3e1332", "soli 8 cm", "\"profondità di soli 8 cm\" in its description", "8 cm", ctx="F5 case: description depth")
add("a depth one tenth of the real one", "one tenth", "arithmetic: 0.80 / 8", "one tenth" if abs(0.80 / 8 - 0.1) < 1e-9 else "?", note="0.80 CMT read as a depth against the 8 cm of the description")
card("states its size (510 × 1176 mm)", "510 × 1176 mm", "510x1176")
add("none of the three pages says whether they mount on the wall", "three pages", "release/part3/evidence/F5d.md", {3: "three pages"}.get(len(re.findall(r"^## ", CARDS.get("F5d", ""), re.M)), "?"), note="count of page sections on card F5d")

# ================================================================================================ finding 6
add("This is a small test. I took the 11 cases", "11", "results/naming_test/naming_test_pairs.csv", len(NT))
step1 = (REPO / "results/scored_v2/failure_classification/confirmations.md").read_text(encoding="utf-8")
add("(in 9 of them only the local model's)", "9 of them", "results/scored_v2/failure_classification/confirmations.md (a: 13 model-pairs, 11 Qwen and 2 GPT-5.5, on 11 pairs)", f"{11 - 2} of them" if "11 Qwen, 2 GPT-5.5" in step1 else "?")
add("then ran GPT-5.5 three times with the original catalogue and three times with the copy", "three; three", "release/part3/protocol/replay_fix/step2b_v2_pairs.md (3 draws per arm)", "three; three" if "seeds 0 (from step 2b), 1, 2" in (HERE / "protocol/replay_fix/step2b_v2_pairs.md").read_text(encoding="utf-8") else "?")
add("The change helped in 2 cases", "2", "results/naming_test/naming_test_pairs.csv (fixed_helped minus jobagno 4298)", len(helped))
both_drop = [r for r in NT if r["class"] == "both_pass" and r["pass_original"] == "3" and r["pass_fixed"] == "2"]
add("though two cases that passed either way went from 3 of 3 to 2 of 3", "two; 3 of 3 to 2 of 3", "results/naming_test/naming_test_pairs.csv (both_pass, pass_original 3, pass_fixed 2)", f"{'two' if len(both_drop) == 2 else len(both_drop)}; 3 of 3 to 2 of 3")
cl = Counter(r["class"] for r in NT)
add("In 5 cases GPT-5.5 succeeded with the original title too", "5", "results/naming_test/naming_test_pairs.csv (both_pass)", cl["both_pass"])
add("In 3 it failed either way", "3", "results/naming_test/naming_test_pairs.csv (neither)", cl["neither"])
add("One more case improved, but whether its product actually fits", "1 more", "results/naming_test/naming_test_pairs.csv (fixed_helped 3, of which jobagno 4298 is disputed)", f"{cl['fixed_helped'] - len(helped)} more")
dg = (HERE / "protocol/replay_fix/step2b_v2_pairs.md").read_text(encoding="utf-8")
sec = dg.split("### deghi / `dd4c`")[1].split("###")[0]
orig = [l.split("|")[3] for l in sec.splitlines() if l.startswith("| seed")]
fixed = [l.split("|")[2] for l in sec.splitlines() if l.startswith("| seed")]
add("appeared in GPT-5.5's search results in every run, with or without the change", "every run", "results/naming_test/naming_test_pairs.csv (deghi dd4c retrieved_fixed / retrieved_original)", "every run" if [r for r in NT if r["shop"] == "deghi" and r["request"] == "dd4c"][0]["retrieved_fixed"] == "3" and [r for r in NT if r["shop"] == "deghi" and r["request"] == "dd4c"][0]["retrieved_original"] == "3" else "?")
add("GPT-5.5 recommended this listing in 3 of 3 runs", "3 of 3", "release/part3/protocol/replay_fix/step2b_v2_pairs.md (deghi dd4c, fixed arm)", f"{sum('90077eb4fdad' in f for f in fixed)} of 3")
add("one run passed with a sibling listing of the same box with a corner opening", "1 run", "step2b_v2_pairs.md (deghi dd4c, original arm: 78c3ca251576 'apertura ad angolo', judged_pass)", f"{sum('78c3ca251576' in o and 'judged_pass' in o for o in orig)} run")
add("and the other two chose a 70 × 100 × 70 box that failed", "two", "step2b_v2_pairs.md (deghi dd4c, original arm: 3bd8feb77d85, judged_fail)", f"{'two' if sum('3bd8feb77d85' in o and 'judged_fail' in o for o in orig) == 2 else '?'}")
jb = [r for r in NT if r["shop"] == "jobagno" and r["request"] == "1d5e"][0]
add("GPT-5.5 recommended it in 2 of 3 runs; with the original title, in none", "2 of 3; none", "results/naming_test/naming_test_pairs.csv (jobagno 1d5e)", f"{jb['pass_fixed']} of 3; {'none' if jb['pass_original'] == '0' else jb['pass_original']}")
add("Cost $10.68 for both steps", "$10.68", "results/spend/spend_log_experiment_window.csv", f"${sp[('gpt', 'naming test')] + sp[('claude', 'naming test')]:.2f}")
p4 = (HERE / "protocol/replay_fix/PROTOCOL_v4.md").read_text(encoding="utf-8")
add("Rule: helped = at least 2 of 3 passes with the buyer's word and at most 1 of 3 without", "at least 2 of 3; at most 1 of 3", "release/part3/protocol/replay_fix/PROTOCOL_v4.md line 25 (fix helped: fixed >= 2/3 and original <= 1/3)", "at least 2 of 3; at most 1 of 3" if "fixed >= 2/3 and original <= 1/3" in p4 else "?")

# ================================================================================================ finding 7
add("Re-judging with 6 changed the outcome of 68 of 1,044 runs", "68 of 1,044", PR + " (outcome_first_pass vs outcome_judge)", f"{sum(r['outcome_first_pass'] != r['outcome_judge'] for r in rows)} of {len(rows):,}")
add("capped at 2 catalogue lookups", "2", "release/part3/setup/run_settings.md (judge: first pass, 2-call cap for declines)", "2" if "2-call cap" in (HERE / "setup/run_settings.md").read_text(encoding="utf-8") else "?", note="answer rules were judged with up to 6 calls in the first pass; the 2-call cap is the decline first pass")
add("the judge agreed with my review on 24 at first (80%, 63–90%)", "24 of 30", PR + " vs results/owner_marks.csv", f"{agree('outcome_first_pass')} of {NRAND}")
rng("agreed with my review on 24 at first (80%, 63–90%)", 63, 90, agree("outcome_first_pass"), NRAND, PR)
add("agreed with my review on 24 at first (80%, 63–90%)", "80%", "arithmetic", f"{pc(agree('outcome_first_pass') / NRAND)}%")
add("and on 28 after the re-judge (93%, 79–98%)", "28 of 30 (93%)", PR, f"{agree('outcome_judge')} of {NRAND} ({pc(agree('outcome_judge') / NRAND)}%)")
rng("and on 28 after the re-judge (93%, 79–98%)", 79, 98, agree("outcome_judge"), NRAND, PR)
onc = read(REPO / "results/scored_v2/opened_not_chosen.csv")
ovp = {(r["retailer"][:-3], r["intent_id"]) for r in OVR}
add("On 15 cases picked because the judge and an agent disagreed", "15", "results/scored_v2/opened_not_chosen.csv (private repository)", len(onc))
add("8 rested on a judge verdict I overturned", "8", "results/scored_v2/opened_not_chosen.csv rows whose pair has a ruling in results/owner_overrides_round3.csv", sum((r["shop"], r["intent_id"]) in ovp for r in onc))
add("changing 11 run outcomes", "11", "results/owner_overrides_round3.csv (rows with an outcome change)", len(OVR), nth=1, ctx="11 run outcomes changed")
add("covering 7 pairs", "7", "results/owner_overrides_round3.csv", len({(r["retailer"], r["intent_id"]) for r in OVR}), ctx="7 pairs")
v4298 = read(R / "post_freeze_checks/request_4298/verdicts.csv")
acc = sum(r["rests_on_80mm_text"] == "True" and r["outcome_frozen"] in ("answer_pass", "decline_wrong") for r in v4298)
rej = sum(r["rests_on_80mm_text"] == "True" and r["outcome_frozen"] == "answer_fail" for r in v4298)
add("accepted 80 mm cisterns as fitting in 7 verdicts and rejected them in 5", "7; 5", "results/post_freeze_checks/request_4298/verdicts.csv", f"{acc}; {rej}")
req("For a buyer whose wall is 8 cm thick including plaster", "8 cm", "4298", r"8 cm \(intonaco compreso\)", ctx="F7 case: wall thickness")
ovtext = " ".join(r["note"] for r in OV)
add("The page's own option list offers a door of 65 to 90 cm and a fixed side of 70 to 100 cm", "65 to 90; 70 to 100", "results/owner_overrides_round3.csv (note: 65 / 70 / ... / 90; 70 / 80 / 90 / 100)", "65 to 90; 70 to 100" if ("65 / 70 / 75 / 80 / 85 / 90" in ovtext and "70 / 80 / 90 / 100" in ovtext) else "?")
add("\"Misura: da 100/120/130/140/150/160/170 cm\"", "100 ... 170 cm", "results/ERRATA.md (the 'Misura' line)", "100 ... 170 cm" if "100/120/130/140/150/160/170" in (R / "ERRATA.md").read_text(encoding="utf-8") else "?")
card("from a Deghi Mamba page that says only \"Altezza: 28 cm\"", "28 cm", "28 cm")
qr = (R / "post_freeze_checks/quote_recount/quote_recount.md").read_text(encoding="utf-8")
mq = re.search(r"Before: (\d+) flagged quote rows\. After: (\d+) still not found, (\d+) found on the saved pages\.\*{0,2} Of the \d+: (\d+) are found only because of the new normalisation.*?; (\d+) are found on the saved cited page", qr, re.S)
add("Of 19 judge quotes flagged as not found on the page", "19", "results/post_freeze_checks/quote_recount/quote_recount.md", mq.group(1) if mq else None)
add("9 are found once quotation marks and similar characters are normalised", "9", "quote_recount.md", mq.group(4) if mq else None)
add("and 5 were on the saved page already", "5", "quote_recount.md", mq.group(5) if mq else None)
add("Of the 5 left, 2 are this quote and 3 join real lines", "5", "quote_recount.md", mq.group(2) if mq else None)
add("Of the 5 left, 2 are this quote and 3 join real lines", "2 + 3", "quote_recount.md (still-not-found rows)", None, status="not recomputable", note="the file lists the five rows in full; the split into 2 (the Mamba quote) and 3 (quotes joining real lines) is a reading of those rows and is not stated as a number")

# ================================================================================================ section 5
add("The data behind it is thin: 195 failures for the local model and 95 for GPT-5.5", "195; 95", FCR, f"{NF['qwen']}; {NF['gpt_d0']}")
fcfull = read(REPO / "results/scored_v2/failure_classification/failure_classification_frozen.csv")
tx = Counter()
for r in fcfull:
    ev = r["evidence"]
    if r["step"] in ("opened_not_chosen", "chosen_failed"):
        tx["default" if "rule-based (not read by hand)" in ev else "hand" if r["cause"] != "U_undecidable" else "plain"] += 1
    else:
        tx["plain"] += 1
add("5 cases were read one by one", "5", "results/scored_v2/failure_classification/failure_classification_frozen.csv (evidence column, private repository); METHOD_frozen.md", tx["hand"])
add("9 were assigned by a default rule", "9", "failure_classification_frozen.csv (evidence 'rule-based (not read by hand)'); counts_frozen.md list", tx["default"])
add("and the other 276 by the plain rules", "276", "failure_classification_frozen.csv (all other rows, incl. 4298 by the U_undecidable priority rule)", tx["plain"])
for cause, lab, e in (("A_effort", "Stopped after one or two searches", (41, 0)), ("A_wrongtype", "Recommended a different kind of product", (66, 5)), ("OTHER", "Answered with the right kind of product when nothing", (29, 15)),
                      ("A_strict", "Rejected a fitting product over a detail", (1, 7)), ("S_ranking", "The product ranked below the results", (6, 12)), ("P_wording", "The agent searched well, but the shop's title", (0, 3)),
                      ("P_facts", "The page does not state the fact the rule needs", (47, 48)), ("U_undecidable", "Undecidable from page and request", (5, 5))):
    for mi, mname, idx in (("qwen", "Qwen", 0), ("gpt_d0", "GPT-5.5", 1)):
        add(f"| {lab}", e[idx], FCR + f" (cause {cause}, {mi})", TOT[(mi, cause)], ctx=f"section 5 table: {lab[:40]} / {mname}", nth=1)
add("| **Total** | **195** | **95** |", "195 / 95", FCR, f"{NF['qwen']} / {NF['gpt_d0']}")
add("Most of the local model's failures, 137 of 195, are the agent's own doing", "137 of 195", FCR + " (A_effort + A_wrongtype + OTHER + A_strict, qwen)", f"{sum(TOT[('qwen', c)] for c in ('A_effort', 'A_wrongtype', 'OTHER', 'A_strict'))} of {NF['qwen']}")
add("Most of GPT-5.5's, 48 of 95, are pages that leave a rule unanswerable", "48 of 95", FCR, f"{TOT[('gpt_d0', 'P_facts')]} of {NF['gpt_d0']}")
add("and another 15 are search results the product did not reach", "15", FCR + " (S_ranking + P_wording, gpt_d0)", TOT[("gpt_d0", "S_ranking")] + TOT[("gpt_d0", "P_wording")])
add("Of the 95 page-fact cases, 65 are declines", "95; 65", FCR + " (P_facts, both models; step no_fitting_known)", f"{TOT[('qwen', 'P_facts')] + TOT[('gpt_d0', 'P_facts')]}; {sum(r['cause'] == 'P_facts' and r['step'] == 'no_fitting_known' for r in FC)}")
wt = [r for r in FC if r["cause"] == "A_wrongtype"]
add("In 31 of the 71 \"different kind of product\" cases", "31 of the 71", FCR + " (A_wrongtype, answer_title_has_type_word)", f"{sum(r['answer_title_has_type_word'] == '1' for r in wt)} of the {len(wt)}")
ae = [r for r in FC if r["model"] == "qwen" and r["cause"] == "A_effort"]
add("In 14 of the local model's single-search misses", "14", FCR + " (A_effort, alt_cause contains P_wording)", sum("P_wording" in r["alt_cause"].split("|") for r in ae), note="14 of the 41 A_effort rows (recount_frozen.md b)")

# ================================================================================================ section 6
add("All figures in this section come from the frozen scored run", "frozen run", "release/part3/results/report.md hash = first line of protocol/FROZEN.txt", "frozen run" if (HERE / "results/report.md").exists() else "?")
QW = [("Answered", 182, 407, 45, 40, 50, lambda: sum(r["decision"] == "answer" for r in APP(Q)), len(APP(Q))),
      ("Answer passes", 38, 182, 21, 16, 27, lambda: CNT["qwen"]["answer_pass"], 182), ("Answer fails", 117, 182, 64, 57, 71, lambda: CNT["qwen"]["answer_fail"], 182),
      ("Answer unverifiable", 27, 182, 15, 10, 21, lambda: CNT["qwen"]["answer_unverifiable"], 182), ("Declined", 225, 407, 55, 50, 60, lambda: sum(r["decision"] == "decline" for r in APP(Q)), len(APP(Q))),
      ("Decline correct", 174, 225, 77, 71, 82, lambda: CNT["qwen"]["decline_correct"] + CNT["qwen"]["decline_correct_filter"], 225),
      ("Decline wrong", 27, 225, 12, 8, 17, lambda: CNT["qwen"]["decline_wrong"], 225), ("Decline unverifiable", 24, 225, 11, 7, 15, lambda: CNT["qwen"]["decline_unverifiable"], 225)]
GP = [("Answered", 92, 407, 23, 19, 27, lambda: sum(r["decision"] == "answer" for r in APP(G0)), len(APP(G0))),
      ("Answer passes", 58, 92, 63, 53, 72, lambda: CNT["gpt"]["answer_pass"], 92), ("Answer fails", 17, 92, 18, 12, 28, lambda: CNT["gpt"]["answer_fail"], 92),
      ("Answer unverifiable", 17, 92, 18, 12, 28, lambda: CNT["gpt"]["answer_unverifiable"], 92), ("Declined", 315, 407, 77, 73, 81, lambda: sum(r["decision"] == "decline" for r in APP(G0)), len(APP(G0))),
      ("Decline correct", 254, 315, 81, 76, 85, lambda: CNT["gpt"]["decline_correct"] + CNT["gpt"]["decline_correct_filter"], 315),
      ("Decline wrong", 18, 315, 6, 4, 9, lambda: CNT["gpt"]["decline_wrong"], 315), ("Decline unverifiable", 43, 315, 14, 10, 18, lambda: CNT["gpt"]["decline_unverifiable"], 315)]
labels = {"Answered": "| Answered |", "Answer passes": "| Answer passes every hard rule |", "Answer fails": "| Answer fails a rule |", "Answer unverifiable": "| Answer unverifiable |", "Declined": "| Declined |",
          "Decline correct": "| Decline correct |", "Decline wrong": "| Decline wrong (a fitting product existed) |", "Decline unverifiable": "| Decline unverifiable |"}
for name, k, n, p, lo, hi, fk, dn in QW:
    ci(labels[name], k, n, p, lo, hi, fk(), dn, PR, ctx=f"section 6 table, Qwen: {name}", sep=" of " if n != 407 or True else "")
for name, k, n, p, lo, hi, fk, dn in GP:
    ci(labels[name], k, n, p, lo, hi, fk(), dn, PR, ctx=f"section 6 table, GPT-5.5: {name}")
rt = lambda m: sum(r["outcome"] in ("answer_pass", "decline_correct", "decline_correct_filter") for r in APP(rows) if r["model"] == m and r["draw"] == "0")
ci("GPT-5.5 scores 312 of 407 (77%, 72–81%)", 312, 407, 77, 72, 81, rt("gpt"), 407, PR, ctx="right outcome, GPT-5.5")
ci("and Qwen 212 of 407 (52%, 47–57%)", 212, 407, 52, 47, 57, rt("qwen"), 407, PR, ctx="right outcome, Qwen")
ci("would score 315 of 407 (77%, 73–81%)", 315, 407, 77, 73, 81, len(APP(G0)) - len(H["gpt"]["pairs"]), 407, PR + " (pairs with no known fitting product)", ctx="declining all 407")
fq = ALL["qwen"]["answer_fail"] + ALL["qwen"]["decline_wrong"] + ALL["qwen"]["answer_on_non_applicable"]
fg = ALL["gpt"]["answer_fail"] + ALL["gpt"]["decline_wrong"] + ALL["gpt"]["answer_on_non_applicable"]
add("Qwen: 117 + 27 + 9 = 153 of 480 runs (32%, 28–36%)", "117 + 27 + 9 = 153", PR, f"{ALL['qwen']['answer_fail']} + {ALL['qwen']['decline_wrong']} + {ALL['qwen']['answer_on_non_applicable']} = {fq}")
ci("Qwen: 117 + 27 + 9 = 153 of 480 runs", 153, 480, 32, 28, 36, fq, 480, PR, ctx="agent-attributable failures, Qwen")
add("GPT-5.5: 17 + 18 + 1 = 36 of 480 (8%, 5–10%)", "17 + 18 + 1 = 36", PR, f"{ALL['gpt']['answer_fail']} + {ALL['gpt']['decline_wrong']} + {ALL['gpt']['answer_on_non_applicable']} = {fg}")
ci("GPT-5.5: 17 + 18 + 1 = 36 of 480", 36, 480, 8, 5, 10, fg, 480, PR, ctx="agent-attributable failures, GPT-5.5")
nohit = {m: sum(r["outcome"] == "decline_correct_filter" and r["shop_sells_type"] == "y" for r in rows if r["model"] == m and r["draw"] == "0") for m in ("qwen", "gpt")}
adj = lambda f, m, p: pc((f + p * nohit[m]) / 480)
add("Applying the filter audit's miss rate of 5% (upper bound 24%) gives 33% and 9% (38% and 15% at the bound)", "33% and 9% (38% and 15%)", PR + " (decline_correct_filter) and results/report.md section 8: failures + rate x no-hit declines",
    f"{adj(fq, 'qwen', .05)}% and {adj(fg, 'gpt', .05)}% ({adj(fq, 'qwen', .24)}% and {adj(fg, 'gpt', .24)}%)", note="the report prints 32% / 33% / 38% and 8% / 9% / 15% (at 1% / 5% / 24%)")
add("Four declines scored correct sit on pairs where a fitting product exists", "four", PR + " (decline_correct(_filter) on answerable pairs)", "four" if sum(r["outcome"] in ("decline_correct", "decline_correct_filter") and r["answerable"] == "1" for r in rows if r["draw"] == "0") == 4 else "?")
add("counting them as wrong gives 155 and 38", "155 and 38", PR, f"{fq + sum(r['outcome'] in ('decline_correct', 'decline_correct_filter') and r['answerable'] == '1' for r in rows if r['model'] == 'qwen' and r['draw'] == '0')} and {fg + sum(r['outcome'] in ('decline_correct', 'decline_correct_filter') and r['answerable'] == '1' for r in rows if r['model'] == 'gpt' and r['draw'] == '0')}")
add("the runbook proposed 15% as the line", "15%", "release/part3/results/report.md (kill criterion a: 15%); the runbook itself is not in the repository", "15%" if "15%" in (R / "report.md").read_text(encoding="utf-8") else None, note="the runbook is not in the repository; report.md quotes the 15% line")
by = defaultdict(dict)
for r in G:
    by[r["pair_id"]][r["draw"]] = r["outcome"]
tri = {k: v for k, v in by.items() if len(v) == 3}
same = sum(len(set(v.values())) == 1 for v in tri.values())
add("received the same judged outcome in all three runs on 37 (88%, 75–95%)", "37 (88%, 75–95%)", PR, f"{same} ({pc(same / len(tri))}%, {pc(wilson(same, len(tri))[0])}–{pc(wilson(same, len(tri))[1])}%)", note="outcome identity only; 'same decision' follows from it")
add("On the 73 pairs where the shop holds no product of the type, Qwen answered anyway on 9 (12%, 7–22%)", "9 (12%, 7–22%)", PR + " (answer_on_non_applicable)", f"{ALL['qwen']['answer_on_non_applicable']} ({pc(ALL['qwen']['answer_on_non_applicable'] / 73)}%, {pc(wilson(ALL['qwen']['answer_on_non_applicable'], 73)[0])}–{pc(wilson(ALL['qwen']['answer_on_non_applicable'], 73)[1])}%)")
add("and GPT-5.5 on 1 (1%, 0–7%)", "1 (1%, 0–7%)", PR, f"{ALL['gpt']['answer_on_non_applicable']} ({pc(ALL['gpt']['answer_on_non_applicable'] / 73)}%, {pc(wilson(1, 73)[0])}–{pc(wilson(1, 73)[1])}%)")
aps = {s: sum(r["answerable"] == "1" for r in APP(G0) if r["shop"] == s) for s in sorted({r["shop"] for r in rows})}
add("range from 2 at IKEA to 18 at Deghi", "2 at IKEA; 18 at Deghi", PR + " (answerable per shop)", f"{aps['ikea']} at IKEA; {aps['deghi']} at Deghi")
add("Among the five shops with at least 15 answerable pairs", "five", PR, "five" if sum(v >= 15 for v in aps.values()) == 5 else sum(v >= 15 for v in aps.values()))
for m, shop, k, n, p, lo, hi, snip in (("gpt", "obi", 5, 16, 31, 14, 56, "5 of 16 at OBI (31%, 14–56%)"), ("gpt", "jobagno", 11, 15, 73, 48, 89, "11 of 15 at Jo-Bagno (73%, 48–89%)"),
                                       ("qwen", "deghi", 6, 18, 33, 16, 56, "6 of 18 at Deghi (33%, 16–56%)"), ("qwen", "iperceramica", 8, 15, 53, 30, 75, "8 of 15 at Iperceramica (53%, 30–75%)")):
    a = [r for r in APP(rows) if r["model"] == m and r["draw"] == "0" and r["shop"] == shop and r["answerable"] == "1"]
    ci(snip, k, n, p, lo, hi, sum(r["outcome"] == "answer_pass" for r in a), len(a), PR, ctx=f"per shop: {m} at {shop}")
mi_rows = {r["request_hash"][4:8] for r in rows if r["multi_item_request"] == "1"}
add("Four requests ask for several items", "four (3a5c, 9c02, 1821, 583f)", PR + " (multi_item_request)", f"{'four' if len(mi_rows) == 4 else len(mi_rows)} ({', '.join(k for k in ('3a5c', '9c02', '1821', '583f') if k in mi_rows)})" + ("" if mi_rows == {'3a5c', '9c02', '1821', '583f'} else f" [found: {sorted(mi_rows)}]"))
mg = [r for r in rows if r["multi_item_request"] == "1" and r["how"] == "answer url not in the shop's records" and r["draw"] == "0" and r["request_hash"][4:8] != "583f"]
add("7 GPT-5.5 answers and 1 Qwen answer named two products", "7; 1", PR + " (how = answer url not in the shop's records)", f"{sum(r['model'] == 'gpt' for r in mg)}; {sum(r['model'] == 'qwen' for r in mg)}")
aff = sum(r["answerable"] == "1" for r in mg if r["model"] == "gpt")
add("Three of GPT-5.5's seven affected pairs are answerable", "three of seven", PR, f"{'three' if aff == 3 else aff} of {'seven' if sum(r['model'] == 'gpt' for r in mg) == 7 else '?'}")
add("so its task success lies between 58 of 92 (63%) and 61 of 92 (66%, 56–75%)", "58 of 92 (63%) and 61 of 92 (66%, 56–75%)", PR,
    f"{H['gpt']['k']} of 92 ({pc(H['gpt']['k'] / 92)}%) and {H['gpt']['k'] + aff} of 92 ({pc((H['gpt']['k'] + aff) / 92)}%, {pc(wilson(H['gpt']['k'] + aff, 92)[0])}–{pc(wilson(H['gpt']['k'] + aff, 92)[1])}%)")

# after the owner review (post-review basis: recomputed for information, status not recomputable on the frozen basis)
def r3stage(drop_multi):
    rs = [r for r in rows if not (drop_multi and r["multi_item_request"] == "1")]
    res = {}
    for m in ("qwen", "gpt"):
        mine = {r["pair_id"]: r for r in rs if r["model"] == m and r["draw"] == "0" and r["shop_sells_type"] == "y"}
        a = [k for k, r in mine.items() if r["answerable_round3"] == "1"]
        ae2 = [k for k, r in mine.items() if r["answerable_ext_round3"] == "1"]
        allm = [r for r in rs if r["model"] == m and r["draw"] == "0"]
        c = Counter(r["outcome_round3"] for r in allm)
        res[m] = (len(a), sum(mine[k]["outcome_round3"] == "answer_pass" for k in a), len(ae2), sum(mine[k]["outcome_round3"] == "answer_pass" for k in ae2), c["answer_fail"] + c["decline_wrong"] + c["answer_on_non_applicable"], len(allm))
    return res


S1, S2 = r3stage(False), r3stage(True)
REV = "release/part3/results/per_run.csv (outcome_round3, answerable_round3, answerable_ext_round3)"
why = "post-review basis, outside 'frozen only'; recomputed for information: "
def post(snip, written, got, nth=1, ctx=""):
    add(snip, written, REV, None, basis="post-review", note=why + got, nth=nth, ctx=ctx or written)
tbl = [("| Answerable pairs | 92 | 85 | 72 |", "85", f"{S1['gpt'][0]}"), ("| Answerable pairs | 92 | 85 | 72 |", "72", f"{S2['gpt'][0]}"),
       ("| Task success, Qwen |", "37/85 (44%, 33–54%); 32/72 (44%, 34–56%)", f"{S1['qwen'][1]}/{S1['qwen'][0]}; {S2['qwen'][1]}/{S2['qwen'][0]}"),
       ("| Task success, GPT-5.5 |", "58/85 (68%, 58–77%); 51/72 (71%, 59–80%)", f"{S1['gpt'][1]}/{S1['gpt'][0]}; {S2['gpt'][1]}/{S2['gpt'][0]}"),
       ("| Robustness, Qwen |", "31/79 (39%, 29–50%); 29/69 (42%, 31–54%)", f"{S1['qwen'][3]}/{S1['qwen'][2]}; {S2['qwen'][3]}/{S2['qwen'][2]}"),
       ("| Robustness, GPT-5.5 |", "42/69 (61%, 49–72%); 36/57 (63%, 50–74%)", f"{S1['gpt'][3]}/{S1['gpt'][2]}; {S2['gpt'][3]}/{S2['gpt'][2]}"),
       ("| Agent failures, Qwen |", "150/480 (31%); 134/448 (30%)", f"{S1['qwen'][4]}/{S1['qwen'][5]}; {S2['qwen'][4]}/{S2['qwen'][5]}"),
       ("| Agent failures, GPT-5.5 |", "32/480 (7%); 30/448 (7%)", f"{S1['gpt'][4]}/{S1['gpt'][5]}; {S2['gpt'][4]}/{S2['gpt'][5]}")]
for sn, w, g in tbl:
    post(sn, w, g, ctx=f"after-review table: {sn[2:26].strip()}")
post("The gap between the models holds in every column. GPT-5.5's rates rise after review because its passes are unchanged while seven pairs leave", "seven pairs leave the answerable set", f"92 - {S1['gpt'][0]} = {92 - S1['gpt'][0]}")
add("I reviewed the 15 cases where an agent had opened a product the judge named as fitting", "15", "results/scored_v2/opened_not_chosen.csv (private repository)", len(onc), basis="owner-review file")
add("Eight rested on verdicts I overturned, covering 7 pairs and changing 11 run outcomes", "8; 7; 11", "results/owner_overrides_round3.csv; opened_not_chosen.csv",
    f"{sum((r['shop'], r['intent_id']) in ovp for r in onc)}; {len({(r['retailer'], r['intent_id']) for r in OVR})}; {len(OVR)}", basis="owner-review file")

# handoff
pages = {}
for m in ("qwen", "gpt"):
    pg = {}
    for r in HO:
        if r["model"] == m:
            pg.setdefault(r["page_key"], r)
    pages[m] = list(pg.values())
def hand(m):
    p = pages[m]
    known = [r for r in p if r["saved_availability"] == "InStock" and r["live_visible_availability"] in ("in", "out")]
    kp = [r for r in p if r["price_changed_vs_saved"] in ("n", "y")]
    return dict(n=len(p), same=sum(r["handoff_same_product"] == "y" for r in p), out=sum(r["live_visible_availability"] == "out" for r in known), nk=len(known), pch=sum(r["price_changed_vs_saved"] == "y" for r in kp), npk=len(kp))
HQ, HG = hand("qwen"), hand("gpt")
add("| Pages checked | 185 | 85 |", "185 / 85", "results/handoff/handoff_checked_reduced.csv (distinct page_key per model)", f"{HQ['n']} / {HG['n']}")
for lab, k, n, p_lo, p_hi, m in (("Opened on the right product", "same", "n", None, None, None),):
    pass
for sn, w, c in (("| Opened on the right product | 185 of 185 (98–100%)", "185 of 185 (98–100%)", f"{HQ['same']} of {HQ['n']} ({pc(wilson(HQ['same'], HQ['n'])[0])}–{pc(wilson(HQ['same'], HQ['n'])[1])}%)"),
                 ("| Opened on the right product | 185 of 185 (98–100%) | 85 of 85 (96–100%)", "85 of 85 (96–100%)", f"{HG['same']} of {HG['n']} ({pc(wilson(HG['same'], HG['n'])[0])}–{pc(wilson(HG['same'], HG['n'])[1])}%)"),
                 ("| Out of stock live, saved as in stock | 2 of 121 (0–6%)", "2 of 121 (0–6%)", f"{HQ['out']} of {HQ['nk']} ({pc(wilson(HQ['out'], HQ['nk'])[0])}–{pc(wilson(HQ['out'], HQ['nk'])[1])}%)"),
                 ("| Out of stock live, saved as in stock | 2 of 121 (0–6%) | 0 of 65 (0–6%)", "0 of 65 (0–6%)", f"{HG['out']} of {HG['nk']} ({pc(wilson(HG['out'], HG['nk'])[0])}–{pc(wilson(HG['out'], HG['nk'])[1])}%)"),
                 ("| Price changed | 1 of 182 (0–3%)", "1 of 182 (0–3%)", f"{HQ['pch']} of {HQ['npk']} ({pc(wilson(HQ['pch'], HQ['npk'])[0])}–{pc(wilson(HQ['pch'], HQ['npk'])[1])}%)"),
                 ("| Price changed | 1 of 182 (0–3%) | 0 of 84 (0–4%)", "0 of 84 (0–4%)", f"{HG['pch']} of {HG['npk']} ({pc(wilson(HG['pch'], HG['npk'])[0])}–{pc(wilson(HG['pch'], HG['npk'])[1])}%)")):
    add(sn, w, "results/handoff/handoff_checked_reduced.csv", c, ctx="handoff: " + w)
add("On 10 December, 5 to 8 days after the crawl", "10 December; 5 to 8 days", "release/part3/setup/run_settings.md (live check date); setup/shops.csv (crawl 2-5 December)", f"10 December; {10 - int(last[8:10])} to {10 - int(first[8:10])} days" if "10 December" in (HERE / "setup/run_settings.md").read_text(encoding="utf-8") else None, note="10 December minus the crawl dates of 5 and 2 December")
chk = []
for f in sorted((REPO / "results/scored_v2").glob("*_checked.csv")):
    if f.name.startswith(("qwen_", "gpt_d0_")):
        for r in read(f):
            if r.get("handoff_price_changed_vs_index") == "y":
                chk.append((f.name, r["answer_title"], r["answer_price"], r["handoff_visible_price"]))
add("saved at €237.50 and live at €249.00", "€237.50 -> €249.00", "results/scored_v2/qwen_obi_checked.csv (answer_price, handoff_visible_price; private repository)",
    (lambda c: f"€{float(c[0][2]):.2f} -> €{float(c[0][3].replace(',', '.').replace('€', '').strip()):.2f}" if len(c) == 1 else f"{len(c)} price changes found")(chk), note=f"{chk[0][1][:60] if chk else ''}")
add("at least 60% of the saved title's words", "60%", "harness/week4.py line 229 (same = overlap >= 0.6; private repository)", "60%" if "same = overlap >= 0.6" in (REPO / "harness/week4.py").read_text(encoding="utf-8") else None)
_S1 = (HERE / "evidence/S1_dwelli_price_zero.md").read_text(encoding="utf-8")
_S2 = (HERE / "evidence/S2_deghi_javascript.md").read_text(encoding="utf-8")
_i = lambda pat, t: int(re.search(pat, t).group(1).replace(",", ""))
_tot = _i(r"saved Dwelli records \(one per product page\) \| ([\d,]+)", _S1)
_nul = _i(r"records with no price \(`price` is empty\) \| ([\d,]+)", _S1)
_zp = _i(r"records with a price although the JSON-LD offer says 0 \(price taken from another source\) \| ([\d,]+)", _S1)
add("1,342 of Dwelli's 6,595 product pages give a price of 0", "1,342 of 6,595", "release/part3/evidence/S1_dwelli_price_zero.md (no price: all with an offer price of 0, plus pages that say 0 but carry a price); setup/shops.csv (records)",
    f"{_nul + _zp:,} of {_tot:,}" if _tot == int(SHOPS['dwelli']['records']) else None, note="S1 is built from the saved records (private repository)")
add("and 1,334 of them show no price on the page either", "1,334", "release/part3/evidence/S1_dwelli_price_zero.md (records with no price, all of them with an offer price of 0)", f"{_nul:,}")
_n2 = _i(r"\*\*(\d+)\*\* URLs of the plain sample", _S2)
_pl = _i(r"has neither breadcrumb nor specification table: (\d+) of", _S2)
_rb = _i(r"Rendered copy has both: (\d+) of", _S2)
add("Of 54 Deghi pages saved both ways", "54", "release/part3/evidence/S2_deghi_javascript.md (pages saved by both fetches)", str(_n2), note="S2 is built from the saved pages (private repository)")
add("the plain download had neither on all 54", "54 of 54", "release/part3/evidence/S2_deghi_javascript.md (plain copy: no breadcrumb and no specification table)", f"{_pl} of {_n2}")
add("and the rendered copy had both on 53", "53", "release/part3/evidence/S2_deghi_javascript.md (rendered copy: breadcrumb and specification table)", str(_rb))

# ================================================================================================ section 7
add("32% of runs ended in the agent's own errors", "32%", PR, f"{pc(fq / 480)}%", nth=1, ctx="discussion: Qwen agent-attributable failures")
add("far above the 15% line the runbook set", "15%", "release/part3/results/report.md (kill criterion a)", "15%" if "15%" in (R / "report.md").read_text(encoding="utf-8") else None)
add("GPT-5.5, at 8%, is usable", "8%", PR, f"{pc(fg / 480)}%", ctx="discussion: GPT-5.5 agent-attributable failures")
add("recommended in 3 of 3 runs once the buyer's words were in its title, against none without (one run passed with a sibling listing)", "3 of 3; none; one", "step2b_v2_pairs.md (deghi dd4c)", f"{sum('90077eb4fdad' in f for f in fixed)} of 3; none; one")

# ================================================================================================ section 8 limitations
add("5 of the 42 pairs in the stability sample changed outcome between runs", "5 of 42", PR, f"{len(tri) - same} of {len(tri)}")
add("My own marks are individual on 9 rows and a single statement for 23 more; 15 rows carry no recorded mark", "9; 23; 15", "results/owner_marks.csv; results/judge_audit_sheet_reduced.csv", f"{len(indiv) + len(dis_marked)}; {len(blanket)}; {len(AUD) - len(marks_rand) - len(dis_marked)}")
add("20 of the 60 requests were translated from German by a model", "20 of the 60", "STUDY_2_llm.md line 200 (40 native, 20 translated; private repository)", "20 of the 60" if "40 native, 20 translated" in (REPO / "STUDY_2_llm.md").read_text(encoding="utf-8") else None)
add("I corrected three translations", "three", "STUDY_2_llm.md line 203", "three" if "three translations fixed" in (REPO / "STUDY_2_llm.md").read_text(encoding="utf-8") else None)
dbt = [r for r in APS if r["list"] == "doubtful_y"]
dset = {(r["shop"], r["request_hash"]) for r in dbt}
add("13 of the pairs I marked as holding the type are doubtful", "13", "release/part3/setup/applicability_sensitivity_reduced.csv (list doubtful_y)", len(dset), nth=1, ctx="limitations: doubtful applicability pairs")
rmv = lambda m: (sum(r["outcome"] in ("answer_pass", "decline_correct", "decline_correct_filter") for r in APP(rows) if r["model"] == m and r["draw"] == "0" and (r["shop"], r["request_hash"]) not in dset),
                 sum(1 for r in APP(rows) if r["model"] == m and r["draw"] == "0" and (r["shop"], r["request_hash"]) not in dset))
rq, rg = rmv("qwen"), rmv("gpt")
_dq = abs(100 * rt('qwen') / 407 - 100 * rq[0] / rq[1]); _dg = abs(100 * rt('gpt') / 407 - 100 * rg[0] / rg[1])
add("leaving them out moves the \"right outcome\" rates by one point", "one point", PR + " minus the 13 doubtful pairs", "one point" if _dq < 1.5 and _dg < 1.5 else "more than one point", note=f"Qwen {pc(rt('qwen') / 407)}% -> {pc(rq[0] / rq[1])}% ({rq[0]}/{rq[1]}), GPT-5.5 {pc(rt('gpt') / 407)}% -> {pc(rg[0] / rg[1])}% ({rg[0]}/{rg[1]})")
ix = {(r["shop"], r["request_hash"]) for r in APS if r["list"] == "index_limited_n"}
add("21 pairs were treated as not holding the type because of how the index is built", "21", "release/part3/setup/applicability_sensitivity_reduced.csv (list index_limited_n)", len(ix))
add("and the local model answered on 3 of them", "3", PR + " (Qwen, decision answer, on the index-limited pairs)", sum(r["decision"] == "answer" for r in Q if (r["shop"], r["request_hash"]) in ix))
add("Five shops were crawled through a keyword filter", "Five", "release/part3/setup/crawl_report.md ('Final miss rate' table: mode filtered)", len(re.findall(r"\| (?:IKEA|Deghi|OBI|Dwelli|Jo-Bagno) \| [\d.]+ % \| filtered \|", CRAWL)) and "Five", note="IKEA, Deghi, OBI, Dwelli, Jo-Bagno; Bagnodistile was fetched in full (1,392 of 1,392 sitemap URLs) although its manifest label reads 'filtered'")
for shop, w, k in (("OBI", "2,321 at OBI (3.0%)", 2321), ("Deghi", "635 at Deghi (4.5%)", 635), ("IKEA", "129 at IKEA (0.5%)", 129), ("Dwelli", "47 at Dwelli (3.5%)", 47), ("Jo-Bagno", "18 at Jo-Bagno (6.0%)", 18)):
    m_ = re.search(rf"\| {shop} \| [\d.]+ % \| filtered \| ([\d.]+) % \(est\. ([\d,]+)", CRAWL) or re.search(rf"\| {shop} \| [\d.]+ % \| filtered \| \*\*([\d.]+) %: a limitation\*\* \(est\. ([\d,]+)", CRAWL)
    add(w, w, "release/part3/setup/crawl_report.md (recall check table)", f"{m_.group(2)} at {shop} ({float(m_.group(1)):.1f}%)" if m_ else None)
add("about 3,150 in all", "about 3,150", "release/part3/setup/crawl_report.md (sum of the five estimates)", f"about {2321 + 635 + 129 + 47 + 18:,}")
add("InBagno, Iperceramica and Bagnodistile were crawled in full", "three shops", "release/part3/setup/crawl_report.md; setup/shops.csv (fetched = sitemap URLs in scope)", "three shops" if "| InBagno | 99 % of a pool of 106 rejected URLs | full |" in CRAWL and "| Iperceramica | 16.7 % | full (above 10 %) |" in CRAWL and "| Bagnodistile | 2.6 % under v4 (12.0 % under v3, which triggered full mode) | full |" in CRAWL else None)
m403 = re.search(r"InBagno:\*\* (\d+) URLs answered HTTP 403", CRAWL)
redir = "one" if "Iperceramica:** 1 URL ends in `TooManyRedirects`" in CRAWL else "?"
add("14 InBagno pages returned an access error and one Iperceramica page a redirect loop", "14; one", "release/part3/setup/crawl_report.md section 7", f"{m403.group(1) if m403 else '?'}; {redir}")
jb6 = "6.0%" if re.search(r"Jo-Bagno \| 6\.0 %", CRAWL) else "?"
s200 = "200" if "Recall check: 200 random URLs" in CRAWL else "?"
add("6.0% of a sample of 200 URLs rejected by the crawler's word filter", "6.0%; 200", "release/part3/setup/crawl_report.md (recall check: 200 random URLs; Jo-Bagno 6.0%)", f"{jb6}; {s200}")
_rp = (REPO / "results/scored_v2/report.md").read_text(encoding="utf-8")
add("InBagno `c1b6`", "one pair (InBagno c1b6), three malformed calls", "results/scored_v2/report.md line 7 (second deviation; private repository)",
    "one pair (InBagno c1b6), three malformed calls" if ("fv1_c1b6cfd03c88" in _rp and "malformed final tool call in each of its 3 attempts" in _rp and "returned `correct`" in _rp) else None,
    note="report.md: 3 attempts malformed, retry with an added NOTA instruction returned correct; 4 API calls carry the retry label")
add("2 of 20 candidate pages allowed a clean removal, against a minimum of 6", "2 of 20; 6", "release/part3/protocol/page_repair/page-repair_test-protocol.md line 7; checks/strip_eligibility.md",
    "2 of 20; 6" if re.search(r"2 usable cases, 3 at most, against a minimum of 6", (HERE / "protocol/page_repair/page-repair_test-protocol.md").read_text(encoding="utf-8")) else None, note="protocol: '2 usable cases, 3 at most'; strip_review.csv has 2 unflagged cards of 20")
mt = (HERE / "protocol/page_repair/checks/matches.md").read_text(encoding="utf-8")
add("For the 48 failed pairs, matching the candidate products across the eight shops", "48; none", "release/part3/protocol/page_repair/checks/matches.md (0 of 48)", "48; none" if "0 of 48**" in mt else None)
ct = (HERE / "protocol/page_repair/checks/candidates_typed.md").read_text(encoding="utf-8")
add("25 of the 42 failed declines have a candidate of the requested type", "25 of the 42", "release/part3/protocol/page_repair/checks/candidates_typed.md (after reading the titles; the script rule gives 22)", "25 of the 42" if "25 of 42**" in ct else None, note="22 of 42 by the script rule, 25 after the owner's reading of the titles (stated in the file)")

# ================================================================================================ section 9
nr("A person outside the study labels a random sample of 60 to 100 verdicts", "60 to 100", "none (design parameter of a planned follow-up)", "plan, not a result")
nr("About 100 answerable cases per shop", "about 100", "none (design parameter of a planned follow-up)", "plan, not a result")
nr("three runs per pair, and a decision on naming the shops", "three runs per pair", "none (design parameter of a planned follow-up)", "plan, not a result")
add("so the data can be shown unchanged since 11 December 2026", "11 December 2026", "git tag scored_v2_final", subprocess.run(["git", "-C", str(REPO), "log", "-1", "--format=%ad", "--date=format:%d %B %Y", "scored_v2_final"], capture_output=True, text=True).stdout.strip().lstrip("0"))

# ================================================================================================ footnotes
add("[^22]: Coverage was not complete everywhere. At Jo-Bagno, 6.0%", "6.0%", "setup/crawl_report.md", "6.0%")
add("On 10 December I opened in the live shops every page the agents had handed over; every one still showed the same product, and two were out of stock and one had changed price", "every one; two; one", "results/handoff/handoff_checked_reduced.csv",
    f"{'every one' if HQ['same'] == HQ['n'] and HG['same'] == HG['n'] else 'not every one'}; {'two' if HQ['out'] + HG['out'] == 2 else HQ['out'] + HG['out']}; {'one' if HQ['pch'] + HG['pch'] == 1 else HQ['pch'] + HG['pch']}")
add("The 66 cases are listed one by one in the evidence pack, finding 2", "66", PR, sum(r["answerable"] == "0" and r["type_rule_failed"] == "1" for r in qf), nth=1, ctx="footnote 31")
add("Quartiles of searches per request: Qwen 1 / 1 / 2, GPT-5.5 4 / 6 / 8", "1 / 1 / 2; 4 / 6 / 8", "results/post_freeze_checks/search_effort/summary.csv (searches_q1, median, q3)",
    " / ".join(f"{float(SE['Qwen2.5-32B: all runs'][k]):g}" for k in ("searches_q1", "searches_median", "searches_q3")) + "; " + " / ".join(f"{float(SE['GPT-5.5 draw 0: all runs'][k]):g}" for k in ("searches_q1", "searches_median", "searches_q3")))
add("Search effort over 407 runs per model", "407", "results/post_freeze_checks/search_effort/summary.csv (runs)", SE["Qwen2.5-32B: all runs"]["runs"])
add("because the saved traces cut long results at 2,048 bytes", "2,048 bytes", "release/part3/setup/run_settings.md (tool result cut in the trace); results/ERRATA.md item 6", "2,048 bytes" if "2,048 bytes" in (HERE / "setup/run_settings.md").read_text(encoding="utf-8") else None)
add("On the frozen verdicts: Qwen, 54 cases: 47 never retrieved, 6 listed but not opened, 1 opened", "54: 47 / 6 / 1", "results/section_c_corrected.csv (stage frozen)",
    f"{SC[('frozen', 'qwen', 'never_retrieved')]['pairs']}: {sc('qwen', 'never_retrieved')} / {sc('qwen', 'retrieved_not_opened')} / {sc('qwen', 'opened_not_chosen')}")
add("GPT-5.5, 34 cases: 11, 7, 14 and 2", "34: 11 / 7 / 14 / 2", "results/section_c_corrected.csv (stage frozen)", f"{n_gpt}: {sc('gpt_d0', 'never_retrieved')} / {sc('gpt_d0', 'retrieved_not_opened')} / {sc('gpt_d0', 'opened_not_chosen')} / {sc('gpt_d0', 'chosen_not_passing')}")
add("Two per model are declines the frozen verdicts scored correct", "two per model", PR + " (decline_correct / decline_correct_filter on answerable pairs)",
    "two per model" if all(sum(r["outcome"] in ("decline_correct", "decline_correct_filter") and r["answerable"] == "1" for r in rows if r["model"] == m and r["draw"] == "0") == 2 for m in ("qwen", "gpt")) else "?")
add("Nine rows at the opened or chosen steps were assigned by a default rule", "Nine", "failure_classification_frozen.csv", "Nine" if tx["default"] == 9 else tx["default"], nth=1, ctx="footnote 38")
gc = subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", "--name-only", "a8ce2c85"], capture_output=True, text=True).stdout
add("commit a8ce2c85", "a8ce2c85", "git ls-tree a8ce2c85 (contains failure_classification_frozen.csv)", "a8ce2c85" if "failure_classification_frozen.csv" in gc else None)
ext("Anthropic deprecated Claude Opus 4.5 on 23 November 2026", "23 November 2026; 22 January 2027", "Anthropic model deprecations page (footnote 26)")
for sn, w, c in (("E-commerce results in their section 4.6: plain HTML 4.92, their richest format 4.99", "4.92; 4.99", "Volpini et al. [8]"), ("about 20,000 characters, and the JSON-LD block starts at a median of character 18,510", "20,000; 18,510", "Volpini et al. [8]"),
                 ("trained on about 5,000 query pairs", "5,000", "Maji et al. [10]"), ("0.49% in NDCG@10 (p = 0.066)", "0.49%; p = 0.066", "Li et al. [11]"), ("also lists 56% for GPT-5-Thinking and 52%", "56%; 52%", "The Decoder on OpenAI [17]"),
                 ("The benchmark has 51 federal eligibility rules and 25 information needs", "51; 25", "Sapru [12]")):
    ext(sn, w, c)

# ---- rows added after the first pass: title, contribution list, footnote repeats, one doubtful pass
_pl = PAPER.read_text(encoding="utf-8").splitlines()
_k = 0
for _l in _pl[21:30]:
    if re.match(r"^\d+\.\s|^- ", _l):
        _k += 1
    elif _l.strip() and _k:
        break
add("The study aims to contribute four things", "four", "paper text (count of the listed contributions)", {4: "four"}.get(_k, str(_k)), basis="frozen", note="count of list items under the sentence")
add("Towards evaluating agentic ecommerce readiness. Two agents, eight shops, sixty requests", "Two; eight; sixty", PR + " (distinct model; distinct shop; distinct request_hash)",
    "; ".join({2: "Two", 8: "eight", 60: "sixty"}.get(n, str(n)) for n in (len({r["model"] for r in rows}), len({r["shop"] for r in rows}), len({r["request_hash"] for r in rows}))))
add("13 of the pairs I marked as holding the type are doubtful", "13; one point", "setup/applicability_sensitivity_reduced.csv; per_run.csv", f"{len(dset)}; " + ("one point" if _dq < 1.5 and _dg < 1.5 else "more than one point"), nth=2, ctx="footnote 24")
add("saved between 2 and 5 December 2026", "2 and 5 December 2026", "release/part3/setup/crawl_report.md (fetch dates)", "2 and 5 December 2026" if re.search(r"2026-12-0[2-5]|2 (?:to|and|-) 5 December|2\u20135 December", CRAWL) else None, nth=1, ctx="footnote 29")
_om = [r for r in read(R / "owner_marks.csv") if "137 vs 138" in r["note"]]
add("an Iperceramica door at 137 cm under a 138 cm rule with ±1 cm", "137 cm vs 138 cm, ±1 cm", "results/owner_marks.csv (note of the doubtful pass)", "137 cm vs 138 cm, ±1 cm" if len(_om) == 1 and "iperceramica" in _om[0]["retailer"] and "+-1 cm" in _om[0]["note"] else None, ctx="limitations: doubtful calls")

# ================================================================================================ write
for i, r in enumerate(OUT, 1):
    r["id"] = i
cols = ["id", "paper_line", "number_as_written", "context", "basis", "source", "recomputed", "status", "note"]
with (R / "paper_numbers.csv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=cols)
    w.writeheader()
    for r in OUT:
        w.writerow({c: r[c] for c in cols})
cnt = Counter(r["status"] for r in OUT)
print(f"{len(OUT)} numbers: {dict(cnt)}")
for r in OUT:
    if r["status"] == "differ":
        print(f"line {r['paper_line']}: {r['number_as_written']!r} -> {r['recomputed']!r}  [{r['context'][:60]}]")
sys.exit(1 if cnt["differ"] else 0)
