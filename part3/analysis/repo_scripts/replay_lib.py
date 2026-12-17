"""Shared code of the replay-and-fix test (steps 1 and 2a). No API calls: only the local embedding model (Ollama, bge-m3).

`fuse` is a line-for-line copy of `harness.index.Index.rank` with the candidate pool as a parameter, so that the production function (pool 50) and the measurement
function (pool 200) are the same code. `check_against_production` asserts that it returns exactly `Index.rank` for the production pool.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis"))
import failure_breakdown as fb                    # noqa: E402
from harness import index as hix                  # noqa: E402
from harness.index import fold, stem, tokenize, doc_text, embed, embed_text, RRF_K   # noqa: E402

HERE = Path(__file__).resolve().parent
PROD_POOL, DEEP_POOL = hix.POOL, 200
FN = {"di", "da", "a", "in", "con", "per", "e", "ed", "o", "il", "lo", "la", "le", "i", "gli", "un", "uno", "una", "del", "della", "dei", "delle", "dello", "al", "alla", "su", "senza", "tra", "fra", "ad", "x", "cm", "mm"}


def read_csv(p: Path) -> list:
    return list(csv.DictReader(p.open(encoding="utf-8")))


def write_csv(p: Path, rows: list, fields: list) -> None:
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


_EMB: dict = {}


def qvec(query: str) -> np.ndarray:
    if query not in _EMB:
        _EMB[query] = embed([query])[0]                  # same call as Index.rank: one query per request
    return _EMB[query]


def fuse(bm25, vecs, query: str, pool: int) -> list:
    """Same code as harness.index.Index.rank; returns [(doc, rrf_score, bm25_rank, dense_rank)] best first."""
    b = bm25.scores(tokenize(query))
    d = vecs @ qvec(query)
    fused = defaultdict(lambda: [0.0, 0, 0])
    for rank, i in enumerate(np.argsort(-b)[:pool], 1):
        if b[i] > 0:
            fused[int(i)][0] += 1 / (RRF_K + rank)
            fused[int(i)][1] = rank
    for rank, i in enumerate(np.argsort(-d)[:pool], 1):
        fused[int(i)][0] += 1 / (RRF_K + rank)
        fused[int(i)][2] = rank
    return sorted(((i, s, br, dr) for i, (s, br, dr) in fused.items()), key=lambda x: -x[1])


class Idx:
    """Search state of one shop: ids, records, BM25, vectors. `original` is harness.index.Index itself; the fixed copy is built by step2a_fix.py."""

    def __init__(self, ids, records, bm25, vecs, label):
        self.ids, self.records, self.bm25, self.vecs, self.label = ids, records, bm25, vecs, label
        self.pos = {x: n for n, x in enumerate(ids)}

    @classmethod
    def original(cls, retailer: str):
        ix = hix.Index(retailer)
        return cls(ix.ids, ix.records, ix.bm25, ix.vecs, "original"), ix

    def lists(self, query: str):
        """(production list: pool 50, deep list: pool 200) as lists of doc positions."""
        prod = [x[0] for x in fuse(self.bm25, self.vecs, query, PROD_POOL)]
        deep = [x[0] for x in fuse(self.bm25, self.vecs, query, DEEP_POOL)]
        return prod, deep


def check_against_production(idx: Idx, ix: "hix.Index", queries: list) -> None:
    for q in queries:
        a = [x[0] for x in fuse(idx.bm25, idx.vecs, q, PROD_POOL)]
        b = [x[0] for x in ix.rank(q)]
        assert a == b, f"fuse() differs from Index.rank for {q!r}"


def best_rank(lst: list, fit_pos: dict) -> tuple:
    """(best 1-based rank among the fitting products, id of that product) or ('', '')."""
    best = ("", "")
    for pid, p in fit_pos.items():
        if p in lst:
            r = lst.index(p) + 1
            if best[0] == "" or r < best[0]:
                best = (r, pid)
    return best


# ------------------------------------------------------------------ inputs
def load_population() -> list:
    return read_csv(HERE / "population_v3.csv")        # protocol v3: population from the corrected section c (population.csv is the v1/v2 one)


def load_refs() -> dict:
    return {r["intent_id"]: r for r in read_csv(HERE / "reference_queries_v2.csv")}


def agent_searches(run_id: str) -> list:
    """[(n, query, k as logged or 10, logged result ids, logged_complete)] of a run, from its trace.
    The trace keeps only the first 2048 bytes of each tool result (harness.agent.TRACE_RESULT_BYTES): a result with k = 10 is cut after about the 6th hit and is no longer valid JSON.
    The ids are then read from the cut text (complete ids only) and logged_complete is False."""
    out = []
    for e in fb.trace_events(run_id):
        if e["event"] == "tool_result" and e["name"] == "search":
            a = e.get("arguments") or {}
            raw = e["result"]
            try:
                ids = [r["id"] for r in json.loads(raw).get("results", [])]
                complete = True
            except (ValueError, AttributeError):
                ids = re.findall(r'"id": "([0-9a-f]{12})"', raw)
                complete = False
            k = max(1, min(int(a.get("k") or 10), 10))
            out.append((e["n"], str(a.get("query", "")), k, ids, complete))
    return out


def modal_k(searches: list) -> int:
    if not searches:
        return 10
    c = Counter(x[2] for x in searches)
    top = max(c.values())
    return max(k for k, v in c.items() if v == top)             # ties go to the larger


def verify_inputs(pop: list, shops: list) -> None:
    """Frozen inputs vs FROZEN.txt / FROZEN_ADDENDUM.txt (aborts on a mismatch), and the index files vs replay_fix/INPUTS_INDEX.txt."""
    fb.check_inputs(_all_run_ids())
    want = {}
    for l in (HERE / "INPUTS_INDEX.txt").read_text(encoding="utf-8").splitlines():
        if l and not l.startswith("#"):
            p = l.split()
            want[p[0]] = p[3:6]
    for s in shops:
        d = hix.INDEX / f"{s}_s2"
        got = [fb.sha(d / f) for f in ("meta.json", "tokens.json", "vectors.npy")]
        assert got == want[s], f"index of {s} differs from INPUTS_INDEX.txt"


def _all_run_ids() -> list:
    from harness.applicability import SHOPS
    runs = {}                                   # same construction as build_population.py (last row per model, shop, request)
    for m, _ in fb.MODELS:
        for s in SHOPS:
            for r in fb.read(fb.OUT / fb.RUN_FILE[m].format(shop=s)):
                runs[(m, r["retailer"], r["intent_id"])] = r["run_id"]
    return list(runs.values())


# ------------------------------------------------------------------ record text
def fields_of(rec: dict) -> dict:
    return {
        "title": rec.get("title") or "",
        "breadcrumb": " > ".join(rec.get("breadcrumb") or []),
        "specs": "\n".join([f"{s['label']}: {s['value']}" for s in rec.get("structured") or [] if s.get("label")] + [f"{p['label']}: {p['value']}" for p in rec.get("spec_pairs") or []]),
        "variants": "\n".join(v["label"] for v in rec.get("variants") or [] if v.get("label")),
        "description": rec.get("description") or "",
    }


def content_words(text: str) -> list:
    return [w for w in re.findall(r"[a-z0-9]+", fold(text)) if w not in FN]


def word_in(word: str, text: str) -> bool:
    toks = set(tokenize(text))
    return all(t in toks for t in tokenize(word)[:1])
