"""Pre-commit scrub of release/part3/. Reports every hit; exit code 1 if any hit is not an accepted one.

    python release/part3/analysis/scrub_check.py        (run from the repository root; reads the withheld request text and records only to look for copies)

Checks: API keys and tokens, absolute local paths, user names, e-mail addresses, forum text (any run of 7 words copied from a request text), page HTML,
page descriptions beyond quoted lines (any run of 10 words copied from the saved description of a product that the release names), very long cells or lines.
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
REL = ROOT / "release" / "part3"
sys.path.insert(0, str(ROOT))
TEXT_EXT = {".md", ".csv", ".txt", ".json", ".py", ".svg", ".sha256", ".yaml", ""}
SKIP = {"scrub_check.py"}
PATS = {
    "api key / token": re.compile(r"sk-[A-Za-z0-9_-]{16,}|sk-ant-[A-Za-z0-9_-]{8,}|AKIA[0-9A-Z]{12,}|ghp_[A-Za-z0-9]{20,}|xox[bp]-[A-Za-z0-9-]{10,}|Bearer\s+[A-Za-z0-9._-]{16,}|(?i:api[_-]?key\s*[=:]\s*\S{8,})|(?i:(password|passwd|secret)\s*[=:]\s*\S+)"),
    "env file": re.compile(r"\.env\b|ANTHROPIC_API_KEY|OPENAI_API_KEY"),
    "absolute local path": re.compile(r"/Users/|/home/[a-z]|/private/var|/var/folders|C:\\\\Users|~/"),
    "user name": re.compile(r"fedepro|Federico(?! Caria)|Federicos-MacBook|deepowl", re.I),  # the author's name "Federico Caria" is allowed since 17 Dec
    "e-mail": re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),
    "page HTML": re.compile(r"<(html|head|body|div|span|script|style|table|li|ul|p|a|img|meta|link)[\s>]|</(div|span|script|body|html|p|a)>", re.I),
}


def words(s):
    return re.findall(r"[\wàèéìòùÀÈÉÌÒÙäöüß']+", s.lower())


def shingles(text, n):
    w = words(text)
    return {" ".join(w[i:i + n]) for i in range(len(w) - n + 1)}


def main():
    hits = []
    files = [p for p in REL.rglob("*") if p.is_file() and p.suffix in TEXT_EXT and p.name not in SKIP and "raw_pages" not in p.name]
    # request text shingles (7 words)
    req = set()
    for l in (ROOT / "intents_scored_v2" / "intents.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            req |= shingles(json.loads(l)["text"], 7)
    # records named in the release: ids (12 hex) and url fragments
    blob_all = {}
    for p in files:
        try:
            blob_all[p] = p.read_text(encoding="utf-8")
        except Exception:
            pass
    ids = set()
    for t in blob_all.values():
        ids |= set(re.findall(r"\b[0-9a-f]{12}\b", t))
    from harness.decline_filter import load_records
    desc = {}
    named = 0
    for s in ["bagnodistile", "deghi", "dwelli", "ikea", "inbagno", "iperceramica", "jobagno", "obi"]:
        for r in load_records(s + "_s2"):
            if r["id"] in ids:
                named += 1
                for f in ("description", "schema_description"):
                    for sh in shingles(r.get(f) or "", 10):
                        desc[sh] = r["id"]
    descset = set(desc)
    for p, t in blob_all.items():
        rel = p.relative_to(REL)
        lines = t.splitlines()
        for i, l in enumerate(lines, 1):
            for name, rx in PATS.items():
                for m in rx.finditer(l):
                    hits.append((name, str(rel), i, l[max(0, m.start() - 30):m.end() + 30].strip()))
            if len(l) > 1500 and p.suffix in (".md", ".csv", ".txt") and not rel.parts[0] in ("hashes",) and not p.name.endswith(".svg"):
                hits.append(("very long line", str(rel), i, f"{len(l)} chars"))
            ws = shingles(l, 7)
            if ws & req:
                hits.append(("request text copied (7 words)", str(rel), i, next(iter(ws & req))))
            ds = shingles(l, 10)
            if ds & descset:
                k = next(iter(ds & descset))
                hits.append(("page description copied (10 words)", str(rel), i, f"record {desc[k]}: {k}"))
    out = {}
    for h in hits:
        out.setdefault((h[0], h[1]), []).append(h)
    print(f"{len(files)} text files scanned; {len(hits)} hits in {len(out)} (check, file) groups; records named in the release: {named}")
    for (c, f), hs in sorted(out.items()):
        print(f"- {c} | {f} | {len(hs)} hit(s), first: line {hs[0][2]}: {hs[0][3][:140]}")
    json.dump([list(h) for h in hits], open("/tmp/scrub_hits.json", "w"), ensure_ascii=False)
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
