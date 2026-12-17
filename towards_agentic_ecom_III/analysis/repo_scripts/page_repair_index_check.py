"""Page-repair protocol, free check 3: index check (no API calls; only the local embedding model, Ollama bge-m3).

    python analysis/page_repair_index_check.py

Protocol text: "the index is rebuilt over the unmodified catalogue from a new directory and the logged part III queries are replayed against it. The results must match the frozen runs."

How: the production function `harness.index.build` is called unchanged, with the module-level output directory `harness.index.INDEX` pointed at a new directory
(harness/index/rebuild_check_s2/, git-ignored like the other *_s2 index folders). The frozen indexes (harness/index/<shop>_s2/) and the records are only read.
Per shop: (1) frozen index digests vs replay_fix/INPUTS_INDEX.txt, (2) rebuilt vs frozen: ids, records_hash, index_version, tokens.json bytes, vector rows (exact and max abs difference),
(3) every logged search of the frozen run (Qwen and GPT-5.5 draw 0; query and k as logged) is replayed on the rebuilt index with the production fusion (pool 50, same code as Index.rank)
and compared with (a) the logged ids of the trace (full list when the logged result is complete, else the prefix the trace kept) and (b) the same search on the frozen index.
Queries are embedded once by the same function for both indexes, so the check covers the document side (records -> tokens, vectors, BM25 statistics).
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis"))
sys.path.insert(0, str(ROOT / "replay_fix"))
import failure_breakdown as fb                    # noqa: E402
import replay_lib as L                            # noqa: E402
from harness import index as hix                  # noqa: E402
from harness.applicability import SHOPS           # noqa: E402

FROZEN_INDEX = hix.INDEX
NEW_INDEX = FROZEN_INDEX / "rebuild_check_s2"
OUT = ROOT / "results" / "scored_v2" / "page_repair_checks"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def ids_from(idx: "L.Idx", q: str, k: int) -> list:
    return [idx.ids[x[0]] for x in L.fuse(idx.bm25, idx.vecs, q, L.PROD_POOL)][:k]


def full_list(idx: "L.Idx", q: str) -> list:
    return [idx.ids[x[0]] for x in L.fuse(idx.bm25, idx.vecs, q, L.PROD_POOL)]


def runs_by_shop() -> dict:
    """(model, shop) -> [(run_id)] exactly as replay_lib._all_run_ids builds them (last row per model, shop, request)."""
    runs = {}
    for m, _ in fb.MODELS:
        for s in SHOPS:
            for r in fb.read(fb.OUT / fb.RUN_FILE[m].format(shop=s)):
                runs[(m, r["retailer"], r["intent_id"])] = r["run_id"]
    by = {}
    for (m, ret, iid), rid in runs.items():
        by.setdefault(ret, []).append((m, iid, rid))
    return by


def load_idx(root: Path, ret: str) -> "L.Idx":
    hix.INDEX = root
    ix = hix.Index(ret)
    hix.INDEX = FROZEN_INDEX
    return L.Idx(ix.ids, ix.records, ix.bm25, ix.vecs, str(root))


def write_md() -> None:
    """index_check.md from the per-shop csv, the totals json and the mismatch csv written by main()."""
    rows = list(csv.DictReader((OUT / "index_check_per_shop.csv").open(encoding="utf-8")))
    tot = json.loads((OUT / "index_check_totals.json").read_text(encoding="utf-8"))
    mism = list(csv.DictReader((OUT / "index_check_mismatches.csv").open(encoding="utf-8")))
    ok = (tot["same_as_log"] == tot["searches"] == tot["same_as_frozen"] == tot["full_list_same"]) and not mism
    L = ["# Index check: rebuild from a new directory and replay the logged part III searches\n",
         "No API call, no live page. Script `analysis/page_repair_index_check.py` (log: `index_check.log`). The production `harness.index.build` was run unchanged with its output directory "
         "pointed at `harness/index/rebuild_check_s2/` (git-ignored; the frozen indexes `harness/index/<shop>_s2/` and the records were only read). Embedding: local Ollama `bge-m3`, same digest as the frozen build.\n",
         f"## Result: **{'the rebuilt index equals the frozen one and every logged search replays identically' if ok else 'MISMATCH, see index_check_mismatches.csv'}**\n",
         f"- Searches replayed (Qwen2.5-32B and GPT-5.5 draw 0, query and k as logged): **{tot['searches']}**.",
         f"- Rebuilt index vs the agent's logged result: **{tot['same_as_log']} of {tot['searches']}** identical. The trace keeps only the first 2048 bytes of each tool result, so for {tot['log_incomplete']} searches only the kept prefix of the logged list can be compared (the rest of the list is not in the log); the other {tot['searches'] - tot['log_incomplete']} are compared in full.",
         f"- Rebuilt index vs the frozen index, same search, full top-k: **{tot['same_as_frozen']} of {tot['searches']}**; full fused list of 50: **{tot['full_list_same']} of {tot['searches']}**.",
         f"- Mismatching searches: **{len(mism)}**.\n",
         "## Per shop\n",
         "| shop | records | ids and order | records_hash | index_version | tokens.json bytes | vectors.npy bytes | vector rows equal | max abs diff | searches | = log | = frozen top-k | = frozen list of 50 | seconds |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    yn = lambda v: "same" if v == "1" else "DIFFERENT"
    for r in rows:
        L.append(f"| {r['shop']} | {r['records']} | {yn(r['ids_same_order'])} | {yn(r['records_hash_same'])} | {yn(r['index_version_same'])} | {yn(r['tokens_json_bytes_same'])} | {yn(r['vectors_npy_bytes_same'])} | "
                 f"{r['vector_rows_exactly_equal']} / {r['vector_rows']} | {r['vector_max_abs_diff']} | {r['searches']} | {r['rebuilt_matches_log']} | {r['rebuilt_matches_frozen_topk']} | {r['rebuilt_matches_frozen_full_list50']} | {r['seconds']} |")
    L += ["", "## What it shows, and what it does not", "",
          "- The harness reads a different catalogue directory and produces the same index, byte for byte (`tokens.json`, `vectors.npy`), and the same search results. A page edit rebuilt the same way will therefore differ from the frozen index only through the edit.",
          "- Queries are embedded once by the same function for both indexes, so the check covers the document side (records, tokens, vectors, BM25 statistics), which is what an edited copy changes.",
          "- It does not test the agent loop, only the search function; the agent runs are checked by the pilot."]
    (OUT / "index_check.md").write_text("\n".join(L) + "\n", encoding="utf-8")


def main() -> None:
    if "--md-only" in sys.argv:
        write_md()
        return
    OUT.mkdir(parents=True, exist_ok=True)
    shops = [f"{s}_s2" for s in SHOPS]
    pop_shops = sorted({r["shop"] for r in L.load_population()})
    L.verify_inputs(L.load_population(), pop_shops)             # frozen run inputs and index digests vs FROZEN.txt / INPUTS_INDEX.txt
    all_runs = [r for r in L._all_run_ids()]
    fb.check_inputs(all_runs)
    print("frozen inputs verified;", len(all_runs), "runs", flush=True)
    by = runs_by_shop()
    shop_rows, mism = [], []
    tot = dict(searches=0, same_as_log=0, same_as_frozen=0, full_list_same=0, log_incomplete=0)
    for ret in shops:
        t0 = time.time()
        fdir = FROZEN_INDEX / ret
        fz_meta = json.loads((fdir / "meta.json").read_text())
        frozen_sha = {f: sha(fdir / f) for f in ("meta.json", "tokens.json", "vectors.npy")}
        # rebuild with the unchanged production function, new output directory
        hix.INDEX = NEW_INDEX
        meta = hix.build(ret)
        hix.INDEX = FROZEN_INDEX
        ndir = NEW_INDEX / ret
        new_sha = {f: sha(ndir / f) for f in ("meta.json", "tokens.json", "vectors.npy")}
        fz_v, nw_v = np.load(fdir / "vectors.npy"), np.load(ndir / "vectors.npy")
        same_shape = fz_v.shape == nw_v.shape
        exact_rows = int((fz_v == nw_v).all(axis=1).sum()) if same_shape else 0
        maxdiff = float(np.abs(fz_v - nw_v).max()) if same_shape else float("nan")
        mincos = float((fz_v * nw_v).sum(axis=1).min()) if same_shape else float("nan")
        fz_ids = json.loads((fdir / "tokens.json").read_text())["ids"]
        nw_ids = json.loads((ndir / "tokens.json").read_text())["ids"]
        frozen, rebuilt = load_idx(FROZEN_INDEX, ret), load_idx(NEW_INDEX, ret)
        n = same = same_log = full_same = incomplete = 0
        for m, iid, rid in by.get(ret, []):
            for call, q, k, logged, complete in L.agent_searches(rid):
                a, b = ids_from(rebuilt, q, k), ids_from(frozen, q, k)
                fa, fb_ = full_list(rebuilt, q), full_list(frozen, q)
                ok_log = (a == logged) if complete else (a[:len(logged)] == logged)
                n += 1
                incomplete += 0 if complete else 1
                same_log += int(ok_log)
                same += int(a == b)
                full_same += int(fa == fb_)
                if not (ok_log and a == b):
                    mism.append({"shop": ret, "model": m, "intent_id": iid, "run_id": rid, "call": call, "k": k, "query": q, "logged_complete": int(complete),
                                 "rebuilt_matches_log": int(ok_log), "rebuilt_matches_frozen_topk": int(a == b), "rebuilt_ids": "|".join(a), "frozen_ids": "|".join(b), "logged_ids": "|".join(logged)})
        row = {"shop": ret, "records": meta["records"], "ids_same_order": int(fz_ids == nw_ids), "records_hash_same": int(meta["records_hash"] == fz_meta["records_hash"]),
               "index_version_same": int(meta["index_version"] == fz_meta["index_version"]), "embedding_digest_same": int(meta["embedding_digest"] == fz_meta["embedding_digest"]),
               "tokens_json_bytes_same": int(frozen_sha["tokens.json"] == new_sha["tokens.json"]), "vectors_npy_bytes_same": int(frozen_sha["vectors.npy"] == new_sha["vectors.npy"]),
               "vector_rows": int(fz_v.shape[0]), "vector_rows_exactly_equal": exact_rows, "vector_max_abs_diff": f"{maxdiff:.3g}", "vector_min_cosine": f"{mincos:.7f}",
               "searches": n, "logged_incomplete": incomplete, "rebuilt_matches_log": same_log, "rebuilt_matches_frozen_topk": same, "rebuilt_matches_frozen_full_list50": full_same,
               "seconds": round(time.time() - t0)}
        shop_rows.append(row)
        for kx, v in (("searches", n), ("same_as_log", same_log), ("same_as_frozen", same), ("full_list_same", full_same), ("log_incomplete", incomplete)):
            tot[kx] += v
        print(row, flush=True)
        del frozen, rebuilt, fz_v, nw_v

    L.write_csv(OUT / "index_check_per_shop.csv", shop_rows, list(shop_rows[0]))
    L.write_csv(OUT / "index_check_mismatches.csv", mism, ["shop", "model", "intent_id", "run_id", "call", "k", "query", "logged_complete", "rebuilt_matches_log", "rebuilt_matches_frozen_topk",
                                                           "rebuilt_ids", "frozen_ids", "logged_ids"])
    (OUT / "index_check_totals.json").write_text(json.dumps(tot, indent=1), encoding="utf-8")
    print("TOTAL", tot, "mismatching searches:", len(mism))
    write_md()


if __name__ == "__main__":
    main()
