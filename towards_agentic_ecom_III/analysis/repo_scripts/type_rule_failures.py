"""Post-freeze count for STUDY_FINAL.MD (no API calls): of the failed answers on pairs where no fitting product was found, how many failed the product-type rule ("tipo").
Reads final_judged.csv and filter_audit.csv (frozen); writes nothing."""
import collections
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "analysis"))
import failure_breakdown as fb                                   # noqa: E402
from harness import scored_v2_analysis as A                      # noqa: E402

F = fb.read(fb.OUT / "final_judged.csv")
ans = A.answerable(F, fb.read(fb.OUT / "filter_audit.csv"))
c = collections.Counter()
for r in F:
    if r["outcome"] != "answer_fail":
        continue
    cons = dict(x.rsplit(":", 1) for x in r["constraints"].split(" | ") if ":" in x)
    c[(r["model"], "answerable" if (r["retailer"], r["intent_id"]) in ans else "non-answerable", cons.get("tipo", "no tipo rule"))] += 1
for k, v in sorted(c.items()):
    print(k, v)
