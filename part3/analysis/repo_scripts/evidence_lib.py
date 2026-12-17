"""Helpers for the evidence pack (no API calls; the local embedding model is used only to replay logged searches).

Everything a card shows is read from saved files: results/scored_v2/* (frozen verdicts, run files, owner files), answer_keys_v2/, intents_scored_v2/, the saved catalogue records
(harness/index/<shop>_s2 and harness/decline_filter.load_records), the agent traces (harness/traces) and the replayed search results (the logged query replayed on the frozen index; the replay
equals the log on 3,723 of 3,723 searches, ERRATA item 6).
"""
from __future__ import annotations

import csv
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis"))
sys.path.insert(0, str(ROOT / "replay_fix"))

import failure_breakdown as fb                                   # noqa: E402
import round3_sensitivity as r3                                  # noqa: E402
from harness.applicability import SHOPS                          # noqa: E402
from harness.decline_filter import load_records                  # noqa: E402
from harness.index import Index                                  # noqa: E402
from harness.records import norm_url                             # noqa: E402
from harness.tools import Tools                                  # noqa: E402

OUT = fb.OUT
PACK = OUT / "evidence_pack"
DOCS = ROOT / "__OUTPUT-DOCS"
MODEL_NAME = {"qwen": "Qwen2.5-32B", "gpt_d0": "GPT-5.5 (draw 0)"}


def read(p) -> list:
    return list(csv.DictReader(Path(p).open(encoding="utf-8", newline="")))


def rel(p) -> str:
    return str(Path(p).resolve().relative_to(ROOT))


def lineno(path, needle: str) -> int:
    """1-based line of the first line of `path` containing `needle` (0 if none)."""
    for i, l in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if needle in l:
            return i
    return 0


def csv_row(path, **kw) -> int:
    """Line number (1 = header) of the first row of a csv whose columns equal kw."""
    for i, r in enumerate(read(path), 2):
        if all(r.get(k) == v for k, v in kw.items()):
            return i
    return 0


def norm(s: str) -> str:
    s = (s or "").replace("\xa0", " ").lower()
    s = re.sub(r"\s*:\s*", ": ", s)
    return re.sub(r"\s+", " ", s).strip()


class Data:
    """Lazy loader of every table the cards need."""

    def __init__(self):
        self.F = read(OUT / "final_judged.csv")
        self.audit = read(OUT / "filter_audit.csv")
        self.keys = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "answer_keys_v2").glob("*.json")}
        self.text = {}
        for l in (ROOT / "intents_scored_v2" / "intents.jsonl").read_text(encoding="utf-8").splitlines():
            if l.strip():
                d = json.loads(l)
                self.text[d["id"]] = d["text"]
        self.runs = {}                    # (model, retailer, intent) -> csv row of the run file (+ run_id)
        for m, _ in fb.MODELS:
            for s in SHOPS:
                for r in read(OUT / fb.RUN_FILE[m].format(shop=s)):
                    self.runs[(m, r["retailer"], r["intent_id"])] = r
        self.fj = {(r["model"], r["retailer"], r["intent_id"]): r for r in self.F}
        self.G, self.ov3, self.excl4 = r3.load_overrides(self.F)
        self.gj = {(r["model"], r["retailer"], r["intent_id"]): r for r in self.G}
        self.ov3_rows = read(OUT / "owner_overrides_round3.csv")
        self.ov_rows = read(OUT / "owner_overrides.csv")
        self.marks = read(OUT / "owner_marks.csv")
        self.recs, self.id2url, self.url2id = {}, {}, {}
        for s in SHOPS:
            ret = s + "_s2"
            for r in load_records(ret):
                self.recs[(ret, r["id"])] = r
                self.id2url[(ret, r["id"])] = r["url"]
                self.url2id[(ret, norm_url(r["url"]))] = r["id"]
        # per-rule verdicts
        self.rule = {}
        for s in SHOPS:
            for c in read(OUT / f"judged_{s}_constraints.csv"):
                self.rule[(c["retailer"], norm_url(c["answer_url"]), c["intent_id"], c["constraint"])] = {
                    "verdict": c["verdict"], "quote": c["quote"], "reason": c["reason"], "src": f"judged_{s}_constraints.csv", "first": c["verdict"]}
        for c in read(OUT / "rejudge_rules.csv"):
            k = (c["retailer"], norm_url(c["answer_url"]), c["intent_id"], c["constraint"])
            old = self.rule.get(k, {})
            self.rule[k] = {"verdict": c["new_verdict"] or "unverifiable", "quote": c["new_quote"], "reason": c["new_reason"], "src": "rejudge_rules.csv (judge_v2_2)", "first": c["old_verdict"]}
        self.fit = r3.build_fit(self.G, self.audit)        # round-3 fitting sets (urls); the frozen ones come from self.F
        self.fit_frozen = r3.build_fit(self.F, self.audit)
        self.answerable_frozen = r3.answerable(self.F, self.audit)
        self.answerable_r3 = r3.answerable(self.G, self.audit)
        self.seen = json.loads((OUT / "section_c_replay_seen.json").read_text(encoding="utf-8"))
        self._tools, self._rep = {}, {}

    # ---------------------------------------------------------------- records
    def rec_by_url(self, ret, url):
        i = self.url2id.get((ret, norm_url(url)))
        return self.recs.get((ret, i)) if i else None

    def hard(self, iid) -> list:
        return [c for c in self.keys[iid]["constraints"] if c.get("kind", "hard") == "hard"]

    # ---------------------------------------------------------------- searches
    def tools(self, ret):
        if ret not in self._tools:
            self._tools[ret] = Tools(Index(ret))
        return self._tools[ret]

    def replay(self, ret, q, k):
        key = (ret, q, k)
        if key not in self._rep:
            self._rep[key] = self.tools(ret).search(q, k)["results"]
        return self._rep[key]

    def searches(self, run_id, ret) -> list:
        """[(call n, query, k, replayed results [hit dicts], logged ids, logged_complete)]"""
        out = []
        for n, q, k, logged, complete in fb_agent_searches(run_id):
            res = self.replay(ret, q, k)
            assert [h["id"] for h in res][:len(logged)] == logged, (run_id, n)
            out.append((n, q, k, res, logged, complete))
        return out

    def opened(self, run_id) -> list:
        return [(e["n"], (e.get("arguments") or {}).get("id")) for e in fb.trace_events(run_id) if e["event"] == "tool_result" and e["name"] == "get_product"]

    def final_event(self, run_id) -> dict:
        return next(e for e in fb.trace_events(run_id) if e["event"] == "final")


def fb_agent_searches(run_id: str) -> list:
    import replay_lib as L
    return L.agent_searches(run_id)


# ------------------------------------------------------------------------------------------------ record fields
def fields_of(rec: dict) -> list:
    """[(field name, text)] for every field of a saved record in which a fact could sit."""
    out = [("title", rec.get("title") or ""), ("breadcrumb", " > ".join(rec.get("breadcrumb") or [])),
           ("price field", f"PREZZO: {rec.get('price')} {rec.get('currency') or ''}".strip()), ("availability field", str(rec.get("availability") or ""))]
    for s in rec.get("structured") or []:
        out.append(("structured data", f"{s.get('label')}: {s.get('value')}"))
    for s in rec.get("spec_pairs") or []:
        out.append((f"spec table ({s.get('surface')})", f"{s.get('label')}: {s.get('value')}"))
    out.append(("description", rec.get("description") or ""))
    if rec.get("schema_description") and rec.get("schema_description") != rec.get("description"):
        out.append(("schema description", rec["schema_description"]))
    for v in rec.get("variants") or []:
        out.append(("variants", " ".join(str(v.get(k)) for k in ("label", "sku", "url") if v.get(k))))
    return out


def locate(rec: dict, quote: str) -> list:
    """Fields of the saved record that contain the judge's quote verbatim (after whitespace and colon-spacing normalisation)."""
    q = norm(quote)
    if not q:
        return []
    q = re.sub(r"^(titolo|breadcrumb|prezzo|disponibilita|specifiche|dati strutturati|descrizione): ", lambda m: m.group(0) if m.group(1) in ("prezzo",) else "", q)
    hits = []
    for name, text in fields_of(rec):
        t = norm(text)
        if q in t:
            hits.append(name)
        elif name == "structured data" or name.startswith("spec table"):
            if q in norm(text.replace(": ", " ")) or q in norm(text.split(": ", 1)[-1]):
                hits.append(name)
    return sorted(set(hits))


def scan(rec: dict, patterns: list) -> dict:
    """pattern -> [(field, snippet)] for every occurrence in every field of the record (case-insensitive regex)."""
    res = {}
    for p in patterns:
        rx = re.compile(p, re.I)
        found = []
        for name, text in fields_of(rec):
            for m in rx.finditer(text):
                a, b = max(0, m.start() - 50), min(len(text), m.end() + 50)
                found.append((name, text[a:b].replace("\n", " ")))
        res[p] = found
    return res


def dump(rec: dict) -> str:
    """The saved record as a readable block: every field, nothing shortened."""
    lines = [f"id: {rec['id']}", f"url: {rec['url']}", f"title: {rec.get('title')}", f"breadcrumb: {' > '.join(rec.get('breadcrumb') or [])}",
             f"price: {rec.get('price')} {rec.get('currency')} (source: {rec.get('price_source')}; raw: {rec.get('price_raw')})", f"availability: {rec.get('availability')}"]
    st = rec.get("structured") or []
    lines.append(f"structured data ({len(st)}):")
    lines += [f"  - {s.get('label')}: {s.get('value')}   [attribute={s.get('attribute')}]" for s in st]
    sp = rec.get("spec_pairs") or []
    lines.append(f"spec table ({len(sp)}):")
    lines += [f"  - {s.get('label')}: {s.get('value')}   [surface={s.get('surface')}]" for s in sp]
    lines.append(f"variants ({len(rec.get('variants') or [])}): " + "; ".join(str(v.get('label')) for v in rec.get("variants") or []))
    lines.append("description:")
    lines.append((rec.get("description") or "").strip() or "(empty)")
    if rec.get("schema_description") and rec["schema_description"] != rec.get("description"):
        lines.append("schema_description:")
        lines.append(rec["schema_description"])
    lines.append(f"saved copy: fetched_at {rec.get('fetched_at')}; raw_path {rec.get('raw_path')}")
    return "\n".join(lines)


def bq(text: str) -> str:
    return "\n".join("> " + l if l.strip() else ">" for l in (text or "").splitlines()) or "> (empty)"
