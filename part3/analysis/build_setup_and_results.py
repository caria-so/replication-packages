"""Build setup/ and the copied or reduced files of results/, protocol/ (run from the repository root; read only on everything frozen).

Frozen files are COPIED byte for byte where released whole; where a file holds request text or page text, a reduced version is written instead (columns dropped, nothing edited).
WITHHELD inputs read here: request text and keys (only to drop them), harness/ code objects (to dump the tool schemas), saved records (record counts and save dates).
"""
import csv
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis"))
REL = ROOT / "release" / "part3"
OUT = ROOT / "results" / "scored_v2"
SHOPS = ["bagnodistile", "deghi", "dwelli", "ikea", "inbagno", "iperceramica", "jobagno", "obi"]
KEYS_QUOTED = ["c201", "d3a7", "dd98", "971a", "daf4", "421d", "6eb1", "1d5e", "dd4c", "9bf4", "945c", "00dd", "4298", "583f", "645e", "ee0f"]


def cp(src, dst):
    dst = REL / dst
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / src, dst)
    return dst


def read(p):
    with Path(p).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def write_csv(path, rows, cols):
    path = REL / path
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols, lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow({c: r.get(c, "") for c in cols})


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def clip(s, n=200):
    s = " ".join((s or "").split())
    return s if len(s) <= n else s[:n - 1] + "…"


# ------------------------------------------------------------------------------------------------ protocol/
def protocol():
    for f in ("FROZEN.txt", "FROZEN_ADDENDUM.txt"):
        cp(f"results/scored_v2/{f}", f"protocol/{f}")
    for v in ("PROTOCOL_v2", "PROTOCOL_v3", "PROTOCOL_v4"):
        cp(f"replay_fix/{v}.md", f"protocol/replay_fix/{v}.md")
        cp(f"replay_fix/{v}.sha256", f"protocol/replay_fix/{v}.sha256")
    for f in ("step1_2a_summary.md",):
        cp(f"replay_fix/{f}", f"protocol/replay_fix/{f}")
    cp("replay_fix/step2b_v2/step2b_v2_pairs.md", "protocol/replay_fix/step2b_v2_pairs.md")
    cp("page_repair_study/page-repair_test-protocol.md", "protocol/page_repair/page-repair_test-protocol.md")      # byte copy, byline included (author named, 17 Dec update)
    cp("__OUTPUT-DOCS/output_towards_evaluating _ecommerce_readiness/protocol.md", "protocol/study_protocol_v0.2_draft.md")                                          # study protocol v0.2, as given by the owner
    d = "results/scored_v2/page_repair_checks"
    for f in sorted(p.name for p in (ROOT / d).iterdir() if p.suffix == ".md" and p.name != "strip_review.md"):
        cp(f"{d}/{f}", f"protocol/page_repair/checks/{f}")


# ------------------------------------------------------------------------------------------------ setup/
def setup():
    P = ROOT / "harness" / "prompts"
    for f in ("system_v3.txt", "system_v3.sha256", "judge_v2_1.txt", "judge_v2_2.txt", "judge_decline_v4.txt", "judge_decline_v5.txt", "judge_prompts.sha256",
              "answer_key_draft_v1.txt", "answer_key_draft_v1.sha256"):
        cp(f"harness/prompts/{f}", f"setup/prompts/{f}")
    from harness import agent, judge
    from harness.tools import SPECS
    schemas = {"agent_tools": SPECS, "agent_final_answer_schema_v3": agent.FINAL_SCHEMA_V3, "agent_final_request_v3": agent.FINAL_REQUEST_V3,
               "judge_answer_schema": judge.ANSWER_SCHEMA, "judge_decline_schema": judge.DECLINE_SCHEMA,
               "judge_tools": "the judge gets the agent's two tools (`agent_tools`, read only) plus a forced `answer` tool whose input schema is the judge_answer_schema or judge_decline_schema",
               "limits": {"agent_tool_budget": agent.TOOL_BUDGET, "trace_result_bytes": agent.TRACE_RESULT_BYTES, "qwen_num_ctx": agent.NUM_CTX}}
    (REL / "setup" / "tool_schemas.json").write_text(json.dumps(schemas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # the system prompt hash printed in the run files must equal the released file
    assert sha(P / "system_v3.txt") == "f21b1f4cd9bc36a1100420dd0c3e43ec70f15bfc826ac2d36ca57d9890593506"
    # threshold rule: the documented rule of harness/forum_thresholds.py (its module docstring and constants), as text
    src = (ROOT / "harness" / "forum_thresholds.py").read_text(encoding="utf-8")
    doc = re.search(r'^"""(.*?)"""', src, re.S).group(1).strip()
    consts = "\n".join(l for l in src.splitlines() if re.match(r"(APPROX_RE|LIMIT_RE|UNIT_ALIASES|DIM_UNITS|PRICE_UNITS|APPROX_PCT) =", l))
    (REL / "setup" / "threshold_rule.md").write_text("# The generic threshold rule for answer keys\n\nText of the module `harness/forum_thresholds.py` (code withheld, on request). A model only extracts each numeric requirement and copies the poster's "
                                                    "qualifier words (prompt `answer_key_thresholds_v1.txt`, withheld: its examples quote requests; sha256 in `hashes/`); this rule then fixes the tolerance, identically for every key.\n\n```\n" + doc +
                                                    "\n```\n\nWord lists and constants the rule uses:\n\n```python\n" + consts + "\n```\n", encoding="utf-8")
    # keys of the requests quoted in the paper
    kd = REL / "setup" / "keys"
    kd.mkdir(parents=True, exist_ok=True)
    listed = []
    for q in KEYS_QUOTED:
        f = next((ROOT / "answer_keys_v2").glob(f"fv1_{q}*.json"))
        shutil.copyfile(f, kd / f.name)
        listed.append((f.stem, sha(f)))
    (REL / "setup" / "keys" / "README.md").write_text(
        "# Answer keys of the requests quoted in the paper\n\n"
        "The other 44 of the 60 keys are withheld (their sha256 is in `hashes/keys_sha256.txt` and `protocol/FROZEN.txt`). A key is one JSON file per request:\n\n"
        "| field | meaning |\n|---|---|\n| `intent_id` | the request id (`fv1_` + hash of the source post's URL) |\n| `product_type` | the product type the request asks for (Italian) |\n"
        "| `applicable_if` | a pair is scored only if the shop sells this type (applicability, decided from the saved catalogue) |\n| `decline_correct_if` | a decline is correct when no product of the shop meets every hard rule |\n"
        "| `constraints[]` | `constraint` (name), `rule` (the checkable rule, Italian), `kind` (`hard` rules decide pass/fail; other kinds do not) |\n| `status` | `final_owner_reviewed_<date>`: reviewed and fixed by the owner before any run |\n\n"
        "Thresholds in a rule were set by `threshold_rule.md`, not by a model. Keys released here (request id, sha256 of the file):\n\n" + "\n".join(f"- `{a}` {b}" for a, b in listed) + "\n", encoding="utf-8")
    # run settings
    rows = {}
    for m in ("qwen", "gpt_d0", "gpt_d1", "gpt_d2"):
        for s in SHOPS:
            for r in read(OUT / f"{m}_{s}.csv"):
                rows.setdefault(m, set()).add((r["seed"], r["temperature"], r["model_digest"], r["prompt_version"], r["prompt_sha256"], r["answer_keys_sha256"]))
    assert all(len(v) == 1 for v in rows.values())
    iv = {s: read(OUT / f"qwen_{s}.csv")[0]["index_version"] for s in SHOPS}
    # shops: records, save dates, report table
    from harness.decline_filter import load_records
    rep = (ROOT / "results" / "scaleup_s2" / "crawl_report.md").read_text(encoding="utf-8")
    tab = {}
    for l in rep.splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) == 9 and c[0] in ("IKEA", "Deghi", "InBagno", "OBI", "Iperceramica", "Dwelli", "Jo-Bagno", "Bagnodistile"):
            tab[c[0].lower().replace("-", "")] = c
    miss = {}
    for l in rep.splitlines():
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) == 4 and c[0] in ("IKEA", "Deghi", "InBagno", "OBI", "Iperceramica", "Dwelli", "Jo-Bagno", "Bagnodistile"):
            miss[c[0].lower().replace("-", "")] = c
    shop_rows = []
    for s in SHOPS:
        recs = load_records(s + "_s2")
        dates = sorted(r["fetched_at"] for r in recs if r.get("fetched_at"))
        t = tab[s]
        shop_rows.append({"shop": s, "records": len(recs), "records_per_crawl_report": t[7], "index_version": iv[s], "index_version_per_crawl_report": t[8].split()[0].strip("`"), "first_page_saved_utc": dates[0], "last_page_saved_utc": dates[-1],
                          "fetch_engine": t[1], "sitemap_urls_in_scope": t[2], "filter_mode": t[3], "kept_fetched": t[4], "product_pages": t[5], "recall_check_miss_rate": miss[s][1], "final_mode_and_miss_rate": f"{miss[s][2]}; {miss[s][3]}"})
        assert str(len(recs)) == t[7].replace(",", ""), (s, len(recs), t[7])
    write_csv("setup/shops.csv", shop_rows, list(shop_rows[0]))
    cp("results/scaleup_s2/crawl_report.md", "setup/crawl_report.md")
    # filter-miss audit (reduced: no quote, no reason)
    fa = read(OUT / "filter_audit.csv")
    write_csv("setup/filter_audit_reduced.csv", [dict(r, shop=r["retailer"][:-3], request_hash=r["intent_id"]) for r in fa],
              ["shop", "request_hash", "declined_by", "n_candidates", "verdict", "fitting_product_found", "candidate_url", "quote_ok", "tool_calls"])
    # applicability (which shop sells which type) and the stability sample, reduced: no request phrase, no example titles
    I = ROOT / "intents_scored_v2"
    ap = read(I / "applicability.csv")
    write_csv("setup/applicability_reduced.csv", [dict(r, request_hash=r["request_id"]) for r in ap],
              ["request_hash", "product_type", "shop", "shop_sells_type", "evidence_count", "min_products", "probe_product_urls"])
    cp("intents_scored_v2/stability_sample.csv", "setup/stability_sample.csv")
    sens = read(I / "applicability_sensitivity.csv")
    write_csv("setup/applicability_sensitivity_reduced.csv", [dict(r, request_hash=r["request_id"]) for r in sens],
              ["list", "request_hash", "shop", "product_type", "shop_sells_type", "evidence_count", "probe_product_urls"])
    q = rows["qwen"].copy().pop()
    g = rows["gpt_d0"].copy().pop()
    settings = f"""# Run settings

All values are read from the run files (`results/scored_v2/{{qwen,gpt_d0,gpt_d1,gpt_d2}}_<shop>.csv`, columns `seed`, `temperature`, `model_digest`, `prompt_version`, `prompt_sha256`, `answer_keys_sha256`, `index_version`) and from the code constants named in the last column. The files are in `hashes/` (FROZEN.txt) but are withheld (they hold request text and page text); every value below was checked to be identical on every row.

| setting | Qwen2.5-32B | GPT-5.5 | source |
|---|---|---|---|
| model | `qwen2.5:32b`, local (Ollama), digest `{q[2]}` | `gpt-5.5-2026-04-23` (API, id logged as `{g[2]}`) | `harness/agent.py` MODEL; run files |
| temperature | 0 | not set: the model refuses 0, default sampling, no reasoning effort set | run files; `harness/backends.py` |
| seed | 0 | draw 0 = seed 0 on all 60 requests; draws 1 and 2 = seeds 1 and 2 on 42 sampled pairs (seeds are sent where the API accepts them; sampling is not repeatable) | run files |
| system prompt | `prompts/system_v3.txt`, sha256 `{q[4]}` | same | run files |
| answer-key set | sha256 `{q[5]}` (aggregate over the 60 keys, in `protocol/FROZEN.txt`) | same | run files |
| tool-call limit per request | 12 | 12 | `harness/agent.py` TOOL_BUDGET |
| tool result cut in the trace | 2,048 bytes | 2,048 bytes | TRACE_RESULT_BYTES (ERRATA item 6 on the consequence) |
| context window | 16,384 tokens | n/a | NUM_CTX |
| max output tokens | n/a | 16,000 | `harness/backends.py` |
| runs | 480 (60 requests x 8 shops) | 480 (draw 0) + 84 (draws 1 and 2, 42 pairs each) | `results/scored_v2/final_judged.csv` |

Judge: `claude-opus-4-5-20251101`, temperature 0, forced `answer` tool call, catalogue tools (the agent's two tools, read only). First pass: answer rules judged with `judge_v2_1` (up to 6 tool calls), declines with `judge_decline_v4` and a 2-call cap; re-judge of every unverifiable rule with `judge_v2_2`; re-judge of hit-declines with `judge_decline_v5` and 6 calls. Order and counts: `results/report.md`, `results/ERRATA.md`.

Dates (UTC, from the logs): catalogue crawl 2 to 5 December 2026 (`setup/shops.csv`; Bagnodistile rebuilt 8 December, `crawl_report.md`); agent runs and judge from 10 December 2026 12:00 (`EXPERIMENT_START` in `harness/scored_v2_run.py`) to 11 December; owner review 11 December; live check of handed-over pages 10 December; post-freeze checks 13 December (`results/spend/`).

Search index per shop (`index_version`): {", ".join(f"{s} `{iv[s]}`" for s in SHOPS)}.
"""
    (REL / "setup" / "run_settings.md").write_text(settings, encoding="utf-8")


# ------------------------------------------------------------------------------------------------ release notes added to two copied READMEs (17 Dec update)
FC_NOTE = """> **Release note (17 December 2026).** This is the README of the private repository, copied with this note added at the top. It names files that are
> not all in this package. Where each one stands:
>
> | named below | in this package |
> |---|---|
> | `__OUTPUT-DOCS/failure_classification.md` (the spec) | withheld; the rules it states are in `METHOD_frozen.md` |
> | `failure_classification.csv` (round-3 view, one row per failure, with evidence text) | **withheld** (page and request text). Released instead: `failure_classification_frozen_reduced.csv` (frozen basis, free-text columns dropped) |
> | `failure_classification_counts.md` / `.csv` (round-3 view) | not released. Frozen basis: `counts_frozen.md` / `.csv` |
> | `spot_check_20_rows.md` | **withheld** (full evidence cards: request and page text) |
> | `confirmations.md` | **withheld** (request and page text) |
> | `METHOD.md` (round-3 view) | not released. Frozen basis: `METHOD_frozen.md` |
> | `analysis/failure_classification.py`, `analysis/failure_classification_checks.py` | released as `../../analysis/repo_scripts/failure_classification.py` and `failure_classification_checks.py`; they need withheld inputs |
> | `owner_overrides_round3.csv` | released as `../owner_overrides_round3.csv` |
>
> The headline table and the numbered notes below describe the round-3 view. The paper uses the frozen basis (`counts_frozen.md`; `diff_round3_vs_frozen.md` lists what differs).

"""
PF_NOTE = """> **Release note (17 December 2026).** Copied from the private repository with this note added. Released from the folders named below:
> `search_effort/` (all three files), `quote_recount/` (`quote_recount.md` and `composite_rows.csv`), `request_4298/` (`verdicts.csv` only).
> **Withheld:** `quote_events.csv` (every judge quote with page text) and `request_4298.md` (request text and depth quotes). The scripts
> `check_search_effort.py`, `check_quote_recount.py` and `check_request_4298.py` are in `../../analysis/repo_scripts/`; they need withheld inputs.

"""


def annotate(rel, note):
    f = REL / rel
    f.write_text(note + f.read_text(encoding="utf-8"), encoding="utf-8")


# ------------------------------------------------------------------------------------------------ results/
def results():
    for f in ("report.md", "ERRATA.md", "sensitivity_round3.md", "sensitivity_round3.csv", "section_c_corrected.md", "section_c_corrected.csv", "owner_marks.csv", "owner_overrides.csv", "owner_overrides_round3.csv"):
        cp(f"results/scored_v2/{f}", f"results/{f}")
    d = "results/scored_v2/failure_classification"
    for f in ("counts_frozen.csv", "counts_frozen.md", "METHOD_frozen.md", "recount_frozen.md", "diff_round3_vs_frozen.md", "README.md"):
        cp(f"{d}/{f}", f"results/failure_classification/{f}")
    annotate("results/failure_classification/README.md", FC_NOTE)
    d = "results/scored_v2/post_freeze_checks"
    cp(f"{d}/README.md", "results/post_freeze_checks/README.md")
    annotate("results/post_freeze_checks/README.md", PF_NOTE)
    cp(f"{d}/search_effort/search_effort.md", "results/post_freeze_checks/search_effort/search_effort.md")
    cp(f"{d}/search_effort/summary.csv", "results/post_freeze_checks/search_effort/summary.csv")
    cp(f"{d}/search_effort/per_run.csv", "results/post_freeze_checks/search_effort/per_run.csv")
    cp(f"{d}/quote_recount/quote_recount.md", "results/post_freeze_checks/quote_recount/quote_recount.md")
    cp(f"{d}/quote_recount/composite_rows.csv", "results/post_freeze_checks/quote_recount/composite_rows.csv")
    cp(f"{d}/request_4298/verdicts.csv", "results/post_freeze_checks/request_4298/verdicts.csv")
    # owner round 2 review sheet without request text and key rule
    r2 = read(OUT / "owner_review_round2.csv")
    write_csv("results/owner_review_round2_reduced.csv", [dict(r, shop=r["retailer"][:-3], request_hash=r["intent_id"], quote=clip(r["quote"])) for r in r2],
              ["row_id", "model", "shop", "request_hash", "verdict_first_pass", "verdict_now", "candidate_url", "quote", "OWNER: verdict"])
    # judge audit sheet (47 rows): verdicts and short quotes only
    sh = read(OUT / "owner_audit_sheet.csv")
    assert len(sh) == 47
    write_csv("results/judge_audit_sheet_reduced.csv", [dict(r, shop=r["retailer"][:-3], request_hash=r["intent_id"], judge_quote_short=clip(r["judge_quote"], 160), owner_judge_right=r["OWNER: judge right? (y/n)"]) for r in sh],
              ["why_in_sheet", "model", "shop", "request_hash", "decision", "outcome", "outcome_first_pass", "outcome_judge", "judge_candidate_url", "judge_quote_short", "owner_judge_right"])
    # naming test (pairs only, no product titles)
    nt = read(ROOT / "replay_fix" / "step2b_v2" / "step2b_v2_pairs.csv")
    write_csv("results/naming_test/naming_test_pairs.csv", nt, ["shop", "request", "class", "pass_fixed", "pass_original", "retrieved_fixed", "retrieved_original"])
    # handoff / freshness (reduced to the check fields)
    from harness.decline_filter import load_records
    from harness.records import norm_url
    rec = {}
    for s in SHOPS:
        for r in load_records(s + "_s2"):
            rec[(s + "_s2", norm_url(r["url"]))] = r
    rows = []
    for m in ("qwen", "gpt_d0"):
        for s in SHOPS:
            for r in read(OUT / f"{m}_{s}_checked.csv"):
                if r["handoff_opens"] != "y":
                    continue
                pk = hashlib.sha1(norm_url(r["answer_url"]).encode()).hexdigest()[:12]
                av = rec[(r["retailer"], norm_url(r["answer_url"]))]["availability"].split("/")[-1]
                rows.append({"model": "qwen" if m == "qwen" else "gpt", "shop": s, "request_hash": r["intent_id"], "page_key": f"{s}:{pk}", "handoff_same_product": r["handoff_same_product"], "handoff_engine": r["handoff_engine"],
                             "saved_availability": av, "live_visible_availability": r["handoff_visible_availability"], "price_mismatch_vs_answer": r["handoff_price_mismatch"], "availability_mismatch": r["handoff_availability_mismatch"],
                             "price_changed_vs_saved": r["handoff_price_changed_vs_index"], "availability_changed_vs_saved": r["handoff_availability_changed_vs_index"]})
    write_csv("results/handoff/handoff_checked_reduced.csv", rows, list(rows[0]))
    # spend log: the experiment window
    usage = [json.loads(l) for l in (ROOT / "results" / "llm_usage.jsonl").read_text(encoding="utf-8").splitlines()]
    win = [d for d in usage if d["ts"] >= "2026-12-10T12:00:00"]

    def usd(d):
        m = d.get("model_asked", "")
        if "gpt" in m:
            c = d.get("tokens_cached", 0)
            return ((d["tokens_in"] - c) * 5 + c * 0.5 + d["tokens_out"] * 30) / 1e6
        if "claude" in m:
            return (d["tokens_in"] * 5 + d["tokens_out"] * 25) / 1e6
        return 0.0
    for d in win:
        d["usd_list_price"] = round(usd(d), 6)
        d.setdefault("tokens_cached", 0)
    write_csv("results/spend/spend_log_experiment_window.csv", win, ["ts", "purpose", "model_asked", "model_answered", "tokens_in", "tokens_cached", "tokens_out", "seconds", "usd_list_price"])


if __name__ == "__main__":
    protocol()
    setup()
    results()
    print("done")
