"""Self-containment check of this package (standard library only; run from release/part3/).

    python analysis/check_package.py

1. Every relative Markdown link ](path) must resolve to a file inside this folder; anything that climbs out with ../ is listed.
2. Lists every mention of a path of the private working repository (results/scored_v2, harness/, intents_scored_v2, answer_keys_v2,
   __OUTPUT-DOCS, specs/, page_repair_study, STUDY_*.md, ...). In frozen copies these are the paths as the files were written (the copies
   are byte-identical and are not edited); FOOTNOTE_MAP.md maps them to the files of this package or says withheld.
Exit code 1 only if a relative link is broken or leaves the folder.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
TEXT = {".md", ".txt", ".csv", ".json", ".py", ".cff", ".sha256", ""}
LINK = re.compile(r"\]\(([^)\s]+)\)")
PRIVATE = re.compile(r"results/scored_v2|harness/|intents_scored_v2|answer_keys_v2|__OUTPUT-DOCS|\bspecs/|page_repair_study|STUDY_[A-Z0-9_]+\.md|STUDY_FINAL|\.\./")
bad, mentions = [], defaultdict(int)
for p in sorted(HERE.rglob("*")):
    if not p.is_file() or p.suffix not in TEXT or "hashes" in p.relative_to(HERE).parts[:1] and p.name.endswith("_sha256.txt"):
        continue
    rel = p.relative_to(HERE)
    try:
        t = p.read_text(encoding="utf-8")
    except Exception:
        continue
    if p.suffix == ".md":
        for m in LINK.finditer(t):
            u = m.group(1).split("#")[0]
            if not u or re.match(r"[a-z]+:", u):
                continue
            tgt = (p.parent / u).resolve()
            if not str(tgt).startswith(str(HERE)) or not tgt.exists():
                bad.append((str(rel), u))
    n = len(PRIVATE.findall(t))
    if n and str(rel) != "analysis/check_package.py":
        mentions[str(rel)] = n
print(f"relative links broken or leaving the folder: {len(bad)}")
for f, u in bad:
    print("  ", f, "->", u)
print(f"files that name a path of the private repository: {len(mentions)} ({sum(mentions.values())} mentions)")
for f, n in sorted(mentions.items()):
    print(f"  {n:4d}  {f}")
sys.exit(1 if bad else 0)
