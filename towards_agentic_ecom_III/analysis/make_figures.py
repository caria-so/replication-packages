"""Figures of the paper: the CSV behind each chart (figures/*.csv) and a plain SVG of each (figures/*.svg). Standard library only.

    python analysis/make_figures.py        (run from release/part3/; reads results/per_run.csv, results/section_c_corrected.csv, results/naming_test/naming_test_pairs.csv)
"""
import csv
import math
import statistics
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
R, F = HERE / "results", HERE / "figures"
Z = 1.959964
NAME = {"qwen": "Qwen2.5-32B", "gpt": "GPT-5.5"}


def wilson(k, n):
    p, d = k / n, 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return max(0, c - h), min(1, c + h)


def read(p):
    with Path(p).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh))


def write(name, rows):
    with (F / name).open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def svg(name, title, w, h, body):
    (F / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" font-family="sans-serif" font-size="12"><rect width="100%" height="100%" fill="white"/>'
                          f'<text x="10" y="18" font-size="14" font-weight="bold">{title}</text>{body}</svg>\n', encoding="utf-8")


COL = {"qwen": "#c05a28", "gpt": "#2b6cb0"}
rows = read(R / "per_run.csv")
d0 = [r for r in rows if r["draw"] == "0" and r["shop_sells_type"] == "y"]
F.mkdir(exist_ok=True)

# ---- figure 1: task success with 95% intervals, main and robustness
f1 = []
for basis, ans in (("all answerable pairs", "answerable"), ("pairs the model did not help define", "answerable_ext")):
    for m in ("gpt", "qwen"):
        a = [r for r in d0 if r["model"] == m and r[ans] == "1"]
        k = sum(r["outcome"] == "answer_pass" for r in a)
        lo, hi = wilson(k, len(a))
        f1.append({"basis": basis, "model": NAME[m], "successes": k, "pairs": len(a), "rate": round(k / len(a), 4), "ci95_low": round(lo, 4), "ci95_high": round(hi, 4)})
write("fig1_task_success.csv", f1)
b = ""
for i, r in enumerate(f1):
    y = 50 + i * 40
    x = lambda v: 260 + v * 400
    m = "qwen" if r["model"].startswith("Qwen") else "gpt"
    b += (f'<text x="10" y="{y + 4}">{r["basis"]}, {r["model"]}</text><line x1="{x(r["ci95_low"])}" x2="{x(r["ci95_high"])}" y1="{y}" y2="{y}" stroke="{COL[m]}" stroke-width="3"/>'
          f'<circle cx="{x(r["rate"])}" cy="{y}" r="5" fill="{COL[m]}"/><text x="{x(r["ci95_high"]) + 8}" y="{y + 4}">{r["successes"]}/{r["pairs"]} ({100 * r["rate"]:.0f}%)</text>')
b += "".join(f'<text x="{260 + v * 400 - 10}" y="225">{int(v * 100)}%</text>' for v in (0, .25, .5, .75, 1))
svg("fig1_task_success.svg", "Figure 1. Task success with 95% Wilson intervals", 800, 240, b)

# ---- figure 2: outcomes per model on the 407 pairs
order = ["answer_pass", "answer_fail", "answer_unverifiable", "answer_on_non_applicable", "decline_correct", "decline_correct_filter", "decline_wrong", "decline_unverifiable"]
f2 = []
for m in ("qwen", "gpt"):
    c = Counter(r["outcome"] for r in d0 if r["model"] == m)
    for o in order:
        if c[o]:
            f2.append({"model": NAME[m], "outcome": o, "runs": c[o], "share_of_407": round(c[o] / 407, 4)})
write("fig2_outcomes.csv", f2)
b, pal = "", dict(zip(order, ["#2f855a", "#c53030", "#b7791f", "#9b2c2c", "#63b3ed", "#90cdf4", "#dd6b20", "#a0aec0"]))
for j, m in enumerate(("Qwen2.5-32B", "GPT-5.5")):
    x0, y = 160, 50 + j * 50
    b += f'<text x="10" y="{y + 15}">{m}</text>'
    for r in [r for r in f2 if r["model"] == m]:
        wd = r["share_of_407"] * 600
        b += f'<rect x="{x0}" y="{y}" width="{wd:.1f}" height="28" fill="{pal[r["outcome"]]}"><title>{r["outcome"]}: {r["runs"]}</title></rect>'
        x0 += wd
b += "".join(f'<rect x="{160 + i * 150}" y="{160 + (i // 4) * 0}" width="0" height="0"/>' for i in range(0))
b += "".join(f'<rect x="{10 + (i % 4) * 190}" y="{160 + (i // 4) * 22}" width="12" height="12" fill="{pal[o]}"/><text x="{28 + (i % 4) * 190}" y="{171 + (i // 4) * 22}">{o}</text>' for i, o in enumerate(order))
svg("fig2_outcomes.svg", "Figure 2. Outcomes on the 407 pairs where the shop sells the type", 800, 220, b)

# ---- figure 3: searches per request
f3 = []
for m in ("gpt", "qwen"):
    ns = sorted(int(r["n_searches"]) for r in d0 if r["model"] == m)
    q = statistics.quantiles(ns, n=4, method="inclusive")
    f3.append({"model": NAME[m], "runs": len(ns), "min": ns[0], "q1": q[0], "median": q[1], "q3": q[2], "max": ns[-1], "runs_with_one_search": sum(n == 1 for n in ns)})
write("fig3_searches.csv", f3)
b = ""
for i, r in enumerate(f3):
    y, x = 55 + i * 50, lambda v: 160 + v * 45
    m = "qwen" if r["model"].startswith("Qwen") else "gpt"
    b += (f'<text x="10" y="{y + 4}">{r["model"]}</text><line x1="{x(r["min"])}" x2="{x(r["max"])}" y1="{y}" y2="{y}" stroke="#999"/><rect x="{x(r["q1"])}" y="{y - 10}" width="{x(r["q3"]) - x(r["q1"]) + 1}" height="20" fill="{COL[m]}" opacity="0.6"/>'
          f'<line x1="{x(r["median"])}" x2="{x(r["median"])}" y1="{y - 12}" y2="{y + 12}" stroke="black" stroke-width="3"/><text x="{x(r["max"]) + 8}" y="{y + 4}">median {r["median"]:g}, quartiles {r["q1"]:g} to {r["q3"]:g}</text>')
svg("fig3_searches.svg", "Figure 3. Searches per request (407 runs per model): median, middle half, range", 800, 140, b)

# ---- figure 4: where each model lost a fitting product (owner-review basis, replayed searches)
f4 = []
for r in read(R / "section_c_corrected.csv"):
    if r["stage"] == "r3":
        f4.append({"model": NAME["qwen" if r["model"] == "qwen" else "gpt"], "step": r["class"], "pairs": r["new"], "answerable_pairs_without_own_pass": r["pairs"]})
write("fig4_where_lost.csv", f4)
b = ""
steps = ["never_retrieved", "retrieved_not_opened", "opened_not_chosen", "chosen_not_passing"]
for j, m in enumerate(("Qwen2.5-32B", "GPT-5.5")):
    x0, y = 160, 50 + j * 50
    tot = int([r for r in f4 if r["model"] == m][0]["answerable_pairs_without_own_pass"])
    b += f'<text x="10" y="{y + 15}">{m} ({tot})</text>'
    for s_, c in zip(steps, ("#c53030", "#dd6b20", "#b7791f", "#718096")):
        n_ = int([r for r in f4 if r["model"] == m and r["step"] == s_][0]["pairs"])
        wd = n_ / tot * 560
        b += f'<rect x="{x0}" y="{y}" width="{wd:.1f}" height="28" fill="{c}"><title>{s_}: {n_}</title></rect><text x="{x0 + 3}" y="{y + 18}" fill="white">{n_ or ""}</text>'
        x0 += wd
b += "".join(f'<text x="{10 + i * 190}" y="170">{s_.replace("_", " ")}</text>' for i, s_ in enumerate(steps))
svg("fig4_where_lost.svg", "Figure 4. Where each model lost a fitting product", 800, 190, b)

# ---- figure 5: naming test
nt = read(R / "naming_test" / "naming_test_pairs.csv")
f5 = [dict(r, disputed_left_out="yes" if (r["shop"], r["request"]) == ("jobagno", "4298") else "") for r in nt]
write("fig5_naming_test.csv", f5)
c = Counter("disputed, left out" if r["disputed_left_out"] else r["class"] for r in f5)
cats = [("fixed_helped", "helped"), ("both_pass", "passed either way"), ("neither", "failed either way"), ("fixed_hurt", "made worse"), ("disputed, left out", "disputed, left out")]
b = "".join(f'<text x="10" y="{50 + i * 28}">{lab}</text><rect x="170" y="{38 + i * 28}" width="{c[k] * 60}" height="18" fill="#2b6cb0"/><text x="{176 + c[k] * 60}" y="{52 + i * 28}">{c[k]}</text>' for i, (k, lab) in enumerate(cats))
svg("fig5_naming_test.svg", "Figure 5. Outcome of the naming test on 11 cases", 600, 200, b)
print("figures written:", sorted(p.name for p in F.iterdir()))
