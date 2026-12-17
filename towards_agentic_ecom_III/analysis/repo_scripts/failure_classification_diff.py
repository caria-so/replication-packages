"""Every row whose step or cause differs between the round-3 view (failure_classification.csv) and the frozen basis (failure_classification_frozen.csv). No API calls.

    python analysis/failure_classification_diff.py        ->  results/scored_v2/failure_classification/diff_round3_vs_frozen.md
"""
from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path

DEST = Path(__file__).resolve().parent.parent / "results" / "scored_v2" / "failure_classification"
MODEL = {"qwen": "Qwen2.5-32B", "gpt_d0": "GPT-5.5 (draw 0)"}


def read(p):
    return list(csv.DictReader((DEST / p).open(encoding="utf-8")))


def why(a: dict, b: dict) -> str:
    out = []
    if a["cause"] == "J_error":
        out.append(f"round-3 owner override ({a['owner_round3']}) is not applied: the row keeps its frozen outcome and gets a rule-based cause")
    if a["step"] != b["step"]:
        out.append(f"fitting set: round 3 `{a['fitting_product_ids'] or 'none'}`, frozen `{b['fitting_product_ids'] or 'none'}`")
    if "rule-based (not read by hand)" in b["evidence"]:
        out.append("default rule for a row at opened_not_chosen / chosen_failed without a reading")
    if a["request_id"].endswith("b6fde1ff9f82") and a["model"] == "gpt_d0" and a["cause"] == "P_facts":
        out.append("hand-read label dropped (OBI 9f82 follows the rule)")
    return "; ".join(out) or "-"


def main() -> None:
    R3, FZ = read("failure_classification.csv"), read("failure_classification_frozen.csv")
    key = lambda r: (r["model"], r["request_id"], r["shop"])
    r3, fz = {key(r): r for r in R3}, {key(r): r for r in FZ}
    only3 = sorted(set(r3) - set(fz))
    onlyF = sorted(set(fz) - set(r3))
    changed = [(r3[k], fz[k]) for k in sorted(set(r3) & set(fz)) if (r3[k]["step"], r3[k]["cause"]) != (fz[k]["step"], fz[k]["cause"])]
    alt_only = [(r3[k], fz[k]) for k in sorted(set(r3) & set(fz)) if (r3[k]["step"], r3[k]["cause"]) == (fz[k]["step"], fz[k]["cause"]) and r3[k]["alt_cause"] != fz[k]["alt_cause"]]
    L = ["# Round-3 view vs frozen basis: rows whose step or cause changes\n",
         "`failure_classification.csv` (step from the round-3 fitting set, `J_error` from the round-3 overrides; 290 frozen rows + 1 `round3_added`) against `failure_classification_frozen.csv` "
         "(frozen fitting set, frozen outcomes, no override). Script `analysis/failure_classification_diff.py`; rows matched on (model, request, shop).\n",
         f"Rows compared: {len(set(r3) & set(fz))}. Step or cause changes: **{len(changed)}** "
         + "(" + ", ".join(f"{MODEL[m]} {sum(1 for a, _ in changed if a['model'] == m)}" for m in MODEL) + "). "
         f"Same step and cause, different `alt_cause` only: {len(alt_only)}. Only in the round-3 file: {len(only3)}. Only in the frozen file: {len(onlyF)}.\n"]
    if only3:
        L += ["Only in the round-3 file: " + ", ".join(f"{MODEL[k[0]]} {k[2]} `{k[1][4:8]}` ({r3[k]['scope']}: {r3[k]['owner_round3']})" for k in only3) + ". It is a failure only after the round-3 override, so it has no frozen row.\n"]
    for m in MODEL:
        sub = [(a, b) for a, b in changed if a["model"] == m]
        L += [f"## {MODEL[m]}: {len(sub)} rows\n"]
        if not sub:
            L += ["None.\n"]
            continue
        L += ["| shop | request | outcome | step: round 3 -> frozen | cause: round 3 -> frozen | alt_cause: round 3 -> frozen | why |", "|---|---|---|---|---|---|---|"]
        for a, b in sub:
            st = f"{a['step']} -> {b['step']}" if a["step"] != b["step"] else f"{a['step']} (same)"
            ca = f"{a['cause']} -> {b['cause']}" if a["cause"] != b["cause"] else f"{a['cause']} (same)"
            al = f"{a['alt_cause'] or '-'} -> {b['alt_cause'] or '-'}" if a["alt_cause"] != b["alt_cause"] else (a["alt_cause"] or "-")
            L.append(f"| {a['shop']} | `{a['request_short']}` | {a['outcome']} | {st} | {ca} | {al} | {why(a, b)} |")
        tr = Counter(f"{a['cause']} -> {b['cause']}" for a, b in sub)
        L += ["", "Cause transitions: " + "; ".join(f"{k} ×{v}" for k, v in sorted(tr.items())) + ".", ""]
    if alt_only:
        L += ["## Same step and cause, different `alt_cause` (not counted above)\n", "| model | shop | request | step | cause | alt_cause: round 3 -> frozen |", "|---|---|---|---|---|---|"]
        L += [f"| {MODEL[a['model']]} | {a['shop']} | `{a['request_short']}` | {a['step']} | {a['cause']} | {a['alt_cause'] or '-'} -> {b['alt_cause'] or '-'} |" for a, b in alt_only]
    (DEST / "diff_round3_vs_frozen.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
