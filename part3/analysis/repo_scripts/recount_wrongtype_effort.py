"""Two recounts on failure_classification_frozen.csv (frozen basis). No API call.

  a) A_wrongtype rows whose answer title carries the buyer's type word (answer_title_has_type_word = 1): the right product family with a narrower key type.
  b) Qwen A_effort rows that also carry P_wording in alt_cause.

python analysis/recount_wrongtype_effort.py   ->  results/scored_v2/failure_classification/recount_frozen.md
"""
import csv
from collections import Counter
from pathlib import Path

D = Path(__file__).resolve().parent.parent / "results" / "scored_v2" / "failure_classification"
rows = list(csv.DictReader((D / "failure_classification_frozen.csv").open(encoding="utf-8")))
wt = [r for r in rows if r["cause"] == "A_wrongtype"]
ae = [r for r in rows if r["cause"] == "A_effort" and r["model"] == "qwen"]
a = Counter((r["model"], r["answer_title_has_type_word"]) for r in wt)
pw = [r for r in ae if "P_wording" in r["alt_cause"].split("|")]
alts = Counter(r["alt_cause"] or "(none)" for r in ae)
L = ["# Recounts on the frozen basis (`failure_classification_frozen.csv`)\n",
     f"## a) A_wrongtype: right product family, narrower key type\n",
     f"A_wrongtype rows: **{len(wt)}** (Qwen {sum(r['model']=='qwen' for r in wt)}, GPT-5.5 {sum(r['model']!='qwen' for r in wt)}).\n",
     "| | answer title has the type word (`answer_title_has_type_word` = 1) | has not (= 0) | total |", "|---|---|---|---|",
     f"| Qwen | {a[('qwen','1')]} | {a[('qwen','0')]} | {a[('qwen','1')]+a[('qwen','0')]} |",
     f"| GPT-5.5 | {a[('gpt_d0','1')]} | {a[('gpt_d0','0')]} | {a[('gpt_d0','1')]+a[('gpt_d0','0')]} |",
     f"| both | **{a[('qwen','1')]+a[('gpt_d0','1')]}** | {a[('qwen','0')]+a[('gpt_d0','0')]} | {len(wt)} |\n",
     f"## b) Qwen A_effort with P_wording as alt_cause\n",
     f"Qwen A_effort rows: **{len(ae)}**; with `P_wording` among `alt_cause`: **{len(pw)}**.\n",
     "| alt_cause of the 41 rows | rows |", "|---|---|"] + [f"| {k.replace('|', ' + ')} | {v} |" for k, v in sorted(alts.items(), key=lambda x: -x[1])]
(D / "recount_frozen.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
