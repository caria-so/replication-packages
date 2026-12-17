"""Section c rebuilt from replayed search results (post-freeze; no API calls; only the local embedding model).

    python analysis/section_c_replayed.py

Why: harness.agent keeps only the first 2048 bytes of each tool result in the trace (TRACE_RESULT_BYTES). A search result with k = 10 is cut after about 6 hits and is no
longer valid JSON; failure_breakdown.trace_view skips results it cannot parse, so the "seen" set (and with it "never retrieved" vs "retrieved, not opened") was read from the
complete results only. Here the full result of every logged search is rebuilt by replaying the logged query with the logged k on the frozen index, and each replay is compared
with the part of the result the trace kept (complete result: identical ids in identical order; cut result: the replay starts with exactly the ids the trace kept).
The classification code is the frozen one (analysis/round3_sensitivity.search_vs_choice), fed with the corrected "seen" set; "opened" is unchanged (get_product arguments).
failure_breakdown.py, round3_sensitivity.py and every frozen file are untouched. Outputs: results/scored_v2/section_c_corrected.{md,csv}, section_c_replay_searches.csv, section_c_replay_seen.json.
"""
from __future__ import annotations

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "replay_fix"))
import replay_lib as L                                           # noqa: E402  (also puts analysis/ and the repo root on sys.path)
import failure_breakdown as fb                                   # noqa: E402
import round3_sensitivity as r3                                  # noqa: E402
from harness.applicability import SHOPS                          # noqa: E402
from harness.decline_filter import load_records                  # noqa: E402
from harness.records import norm_url                             # noqa: E402
from harness.wilson import fmt                                   # noqa: E402

OUT = fb.OUT
MODELS = fb.MODELS
STAGES = r3.STAGES


def corrected_seen(runs: dict, id2url: dict) -> tuple:
    """-> (seen: run_id -> set of normalised urls in the replayed results, rows: one per logged search)."""
    idxs, rows, seen = {}, [], {}
    for s in SHOPS:
        ret = s + "_s2"
        idxs[ret] = L.Idx.original(ret)
        print(ret, len(idxs[ret][0].ids), "records", flush=True)
    for (m, ret, iid), rid in sorted(runs.items()):
        idx, ix = idxs[ret]
        urls = set()
        for n, q, k, logged, complete in L.agent_searches(rid):
            prod = [x[0] for x in L.fuse(idx.bm25, idx.vecs, q, L.PROD_POOL)]
            rep = [idx.ids[p] for p in prod[:k]]
            match = (rep == logged) if complete else (rep[:len(logged)] == logged)
            rows.append({"model": m, "retailer": ret, "intent_id": iid, "run_id": rid, "n": n, "k": k, "query": q, "logged_complete": int(complete), "logged_n": len(logged),
                         "replay_n": len(rep), "match": int(match)})
            for i in set(rep) | set(logged):                       # the union is the replay when it matches the log (always, see the match rate)
                urls.add(norm_url(id2url[i]))
        seen[rid] = urls
    return seen, rows, idxs


def main() -> None:
    F = fb.read(OUT / "final_judged.csv")
    audit = fb.read(OUT / "filter_audit.csv")
    runs = {}
    for m, _ in MODELS:
        for s in SHOPS:
            for r in fb.read(OUT / fb.RUN_FILE[m].format(shop=s)):
                runs[(m, r["retailer"], r["intent_id"])] = r["run_id"]
    manifest = fb.check_inputs(list(runs.values()))
    L.verify_inputs([], SHOPS)
    ids = {json.loads(l)["id"] for l in (ROOT / "intents_scored_v2" / "intents.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    G, ov, excl4 = r3.load_overrides(F)
    excl3 = {i for i in ids if i[4:8] in r3.THREE}
    excl4 |= excl3
    assert len(excl3) == 3 and len(excl4) == 4
    id2url = {}
    for s in SHOPS:
        for rec in load_records(s + "_s2"):
            id2url[rec["id"]] = rec["url"]
    data = {"frozen": (F, audit), "r3": (G, audit), "r3x": ([r for r in G if r["intent_id"] not in excl4], [a for a in audit if a["intent_id"] not in excl4])}

    seen_new, rows, idxs = corrected_seen(runs, id2url)
    for ret, (idx, ix) in idxs.items():                            # the replay function is the production function
        probe = [r["query"] for r in rows if r["retailer"] == ret][:8]
        if probe:
            L.check_against_production(idx, ix, probe)
    print("fuse() == Index.rank on the probe queries of every shop", flush=True)

    old_cache, new_cache = {}, {}
    for rid in runs.values():
        seen_old, opened = fb.trace_view(rid, id2url)
        old_cache[rid] = (seen_old, opened)
        assert seen_old <= seen_new[rid], f"{rid}: the replay misses a url that the trace shows"
        new_cache[rid] = (seen_new[rid], opened)
    OLD = {st: r3.search_vs_choice(R, au, runs, id2url, old_cache) for st, (R, au) in data.items()}
    NEW = {st: r3.search_vs_choice(R, au, runs, id2url, new_cache) for st, (R, au) in data.items()}
    ref = {(r["stage"], r["model"], r["key"]): int(r["count"]) for r in fb.read(OUT / "sensitivity_round3.csv") if r["section"] == "c"}
    for st in OLD:
        for m, _ in MODELS:
            c = Counter(x["class"] for x in OLD[st] if x["model"] == m)
            for k_ in r3.SC:
                assert c[k_] == ref[(st, m, k_)], f"the frozen classification does not reproduce sensitivity_round3.csv: {st} {m} {k_}"

    # ---- replay statistics
    st_rows = []
    md = ["# Section c rebuilt from replayed search results (post-freeze)\n",
          "ERRATA item 6. Produced by `analysis/section_c_replayed.py`; no API calls (the local embedding model only). The frozen files, `failure_breakdown.py` and `round3_sensitivity.py` are unchanged. "
          "The classes are the frozen ones (`round3_sensitivity.search_vs_choice`); only the set of products the agent *saw* changes: it is read from the replayed result of every logged search instead of from the parseable part of the trace.\n",
          "## 1. The defect and the replay\n",
          "`harness/agent.py` writes each tool result into the trace cut to 2,048 bytes (`TRACE_RESULT_BYTES`). A `search` result with k = 10 is about 3,200 bytes, so it is cut after about 6 hits and is not valid JSON; `failure_breakdown.trace_view` skips such a result. "
          "Every logged search was replayed on the frozen index with its logged query and k (production fusion, pool 50; `fuse()` is asserted equal to `Index.rank`). "
          "A replay **matches** when, for a complete logged result, it returns the same ids in the same order, and for a cut result it starts with exactly the ids the trace kept.\n",
          "| model | searches | k = 10 | k = 5 | logged result complete | logged result cut (truncated) | complete: exact match | cut: prefix match | mismatches | match rate |", "|---|---|---|---|---|---|---|---|---|---|"]
    for m, name in MODELS:
        rs = [r for r in rows if r["model"] == m]
        kc = Counter(r["k"] for r in rs)
        comp = [r for r in rs if r["logged_complete"]]
        cut = [r for r in rs if not r["logged_complete"]]
        md.append(f"| {name} | {len(rs)} | {kc[10]} | {kc[5]} | {len(comp)} | {len(cut)} ({100 * len(cut) / len(rs):.1f}%) | {sum(r['match'] for r in comp)}/{len(comp)} | {sum(r['match'] for r in cut)}/{len(cut)} | {sum(1 - r['match'] for r in rs)} | **{sum(r['match'] for r in rs)}/{len(rs)}** |")
        st_rows.append((m, len(rs), len(cut)))
    qs = [r for r in rows if r["model"] == "qwen"]
    qcut = [r for r in qs if not r["logged_complete"]]
    md.append(f"\nQwen: **{len(qcut)} of its {len(qs)} searches were truncated** in the trace ({sum(1 for r in qcut if r['k'] == 10)} with k = 10, {sum(1 for r in qcut if r['k'] == 5)} with k = 5: a k = 5 result with long titles or urls also exceeds 2,048 bytes). "
              f"Searches replayed over the {len(runs)} runs: {len(rows)}.\n")
    changed = [rid for rid in runs.values() if old_cache[rid][0] != new_cache[rid][0]]
    md.append(f"Runs whose seen set grows with the replay: {len(changed)} of {len(runs)} (Qwen {sum(1 for (m, _, _), rid in runs.items() if m == 'qwen' and rid in changed)}, GPT-5.5 {sum(1 for (m, _, _), rid in runs.items() if m == 'gpt_d0' and rid in changed)}).\n")

    # ---- old vs new
    md += ["## 2. Section c, old and new\n",
           "Answerable pairs without the model's own pass, by what the run did (never retrieved / retrieved, not opened / opened, not chosen / chosen, not passing). `old` = the trace as parsed (reproduces `failure_analysis.md` and `sensitivity_round3.md`, asserted); `new` = replayed results.\n",
           "| model | stage | pairs | never retrieved: old -> new | retrieved, not opened: old -> new | opened, not chosen: old -> new | chosen, not passing: old -> new |", "|---|---|---|---|---|---|---|"]
    csv_rows = []
    for m, name in MODELS:
        for st, lbl in STAGES:
            co = Counter(x["class"] for x in OLD[st] if x["model"] == m)
            cn = Counter(x["class"] for x in NEW[st] if x["model"] == m)
            n = sum(co.values())
            assert n == sum(cn.values())
            md.append(f"| {name if st == 'frozen' else ''} | {lbl} | {n} | " + " | ".join(f"{co[c]} -> **{cn[c]}**" for c in r3.SC) + " |")
            for c in r3.SC:
                csv_rows.append({"stage": st, "model": m, "class": c, "old": co[c], "new": cn[c], "pairs": n})
    md.append("")
    md += ["### Pairs whose class changes\n", "| stage | model | shop | request | own outcome | old | new |", "|---|---|---|---|---|---|---|"]
    chg = 0
    for st in ("frozen", "r3x"):
        oldc = {(x["model"], x["retailer"], x["intent_id"]): x for x in OLD[st]}
        for x in NEW[st]:
            o = oldc[(x["model"], x["retailer"], x["intent_id"])]
            if o["class"] != x["class"]:
                md.append(f"| {st} | {x['model']} | {x['retailer'][:-3]} | `{x['intent_id'][4:8]}` | {x['own_outcome']} | {o['class']} | {x['class']} |")
                chg += 1
    md.append("")
    md += ["## Inputs (sha256)\n", "| file | sha256 | status |", "|---|---|---|"] + [f"| `{rel}` | `{d}` | {s_} |" for rel, d, s_ in manifest] + [""]
    (OUT / "section_c_corrected.md").write_text("\n".join(md), encoding="utf-8")
    L.write_csv(OUT / "section_c_corrected.csv", csv_rows, ["stage", "model", "class", "old", "new", "pairs"])
    L.write_csv(OUT / "section_c_replay_searches.csv", rows, ["model", "retailer", "intent_id", "run_id", "n", "k", "query", "logged_complete", "logged_n", "replay_n", "match"])
    (OUT / "section_c_replay_seen.json").write_text(json.dumps({rid: sorted(u) for rid, u in sorted(seen_new.items())}, ensure_ascii=False), encoding="utf-8")
    print("\n".join(md[:60]))


if __name__ == "__main__":
    main()
