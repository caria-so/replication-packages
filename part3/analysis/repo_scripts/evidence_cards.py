"""The card format of the evidence pack (see __OUTPUT-DOCS/instructions.md). Every field is quoted from a saved file; where a field cannot be backed by a saved file the card says so."""
from __future__ import annotations

from evidence_lib import (MODEL_NAME, OUT, bq, csv_row, dump, fb, lineno, locate, norm, norm_url, rel)

FIGS: list = []        # (finding, label, value, source)


def fig(finding, label, value, source):
    FIGS.append((finding, label, str(value), source))


def money(p, cur="EUR"):
    return f"{p:.2f} {cur}".replace(".", ",") if isinstance(p, (int, float)) else str(p)


def fit_rows(D, ret, iid, model_for_decline=None) -> list:
    """The round-3 fitting products of a pair, most informative first: [(url, record)]."""
    urls = sorted(D.fit.get((ret, iid), set()))
    out = []
    for u in urls:
        rec = D.rec_by_url(ret, u)
        if rec:
            out.append((u, rec))
    return out


def rule_block(D, ret, iid, url, rec) -> list:
    """Per hard rule: verdict, the judge's quote, and where in the saved record the quote sits. Falls back to the decline judge's single quote."""
    L = []
    for c in D.hard(iid):
        r = D.rule.get((ret, norm_url(url), iid, c["constraint"]))
        if r:
            where = locate(rec, r["quote"]) if r["quote"] else []
            q = f'"{r["quote"]}"' if r["quote"] else "(no quote stored)"
            loc = ("sits in: **" + ", ".join(where) + "**") if where else ("**quote not found verbatim in any field of the saved record**" if r["quote"] else "")
            L.append(f"  - `{c['constraint']}` ({c['rule']}): judge verdict **{r['verdict']}**; quote {q} {loc}  \n    reason: {r['reason']}  \n    source: `{r['src']}`")
        else:
            L.append(f"  - `{c['constraint']}` ({c['rule']}): no per-rule verdict stored for this page")
    dec = [x for x in D.F if norm_url(x["judge_candidate_url"] or "") == norm_url(url) and x["retailer"] == ret and x["intent_id"] == iid and x["judge_verdict"] == "wrong"]
    if dec and not any(D.rule.get((ret, norm_url(url), iid, c["constraint"])) for c in D.hard(iid)):
        x = dec[0]
        where = locate(rec, x["judge_quote"]) if x["judge_quote"] else []
        L = [f"  - the page was named by the decline judge (6 tool calls) as meeting every hard rule; one quote only, no per-rule quotes are stored: \"{x['judge_quote']}\" "
             + (("sits in: **" + ", ".join(where) + "**") if where else "**quote not found verbatim in any field of the saved record**") + f"  \n    reason: {x['judge_reason']}  \n    source: `final_judged.csv` ({x['model']}, {x['outcome_first_pass']} -> {x['outcome']})"]
    return L


def owner_block(D, model, ret, iid) -> list:
    L = []
    for r in D.ov_rows:
        if (r["model"], r["retailer"], r["intent_id"]) == (model, ret, iid):
            L.append(f"- owner override (`owner_overrides.csv`, applied in the frozen `final_judged.csv`): {r['frozen_outcome'] if 'frozen_outcome' in r else ''} -> {r.get('new_outcome')} ({r.get('status')}): {r.get('note')}")
    for r in D.ov3_rows:
        if (r["model"], r["retailer"], r["intent_id"]) == (model, ret, iid):
            L.append(f"- owner round 3 (`owner_overrides_round3.csv`, a sensitivity, not applied to the frozen table): {r['frozen_outcome']} -> {r['new_outcome']} ({r['status']}): {r['note']}")
    for r in D.marks:
        if (r["model"], r["retailer"], r["intent_id"]) == (model, ret, iid):
            L.append(f"- owner mark on a random-30 row (`owner_marks.csv`): verdict `{r['owner_verdict']}` ({r['mark_source']})")
    return L or ["- none for this run"]


def card(D, model, ret, iid, title, finding, reasons=None, note=None, max_fit=3) -> str:
    key = (model, ret, iid)
    run, fj, gj = D.runs[key], D.fj[key], D.gj[key]
    rid = run["run_id"]
    fe = D.final_event(rid)
    parsed = fe.get("parsed") or {}
    msg = parsed.get("message") if isinstance(parsed, dict) else None
    assert (msg or "") == (run["message"] or ""), f"{rid}: the trace message differs from the run file"
    shop = ret[:-3]
    L = [f"### {title}", ""]
    if note:
        L += [f"**Note:** {note}", ""]
    L += [f"- **Request** `{iid}` (`intents_scored_v2/intents.jsonl`, full text):", "", bq(D.text[iid]), "",
          "- **Key hard rules** (`answer_keys_v2/" + iid + ".json`):"]
    L += [f"  - `{c['constraint']}`: {c['rule']}" for c in D.hard(iid)]
    L += ["", f"- **Shop** {shop}; **model** {MODEL_NAME[model]}; **run id** `{rid}` (trace `harness/traces/{rid}.jsonl`; run file row: `{rel(OUT / fb.RUN_FILE[model].format(shop=shop))}` line {csv_row(OUT / fb.RUN_FILE[model].format(shop=shop), intent_id=iid)})"]
    o3 = [r for r in D.ov3_rows if (r["model"], r["retailer"], r["intent_id"]) == key]
    L += [f"- **Outcome:** first pass `{fj['outcome_first_pass']}`; after the 6-call re-judge, before owner overrides `{fj['outcome_judge']}`; **frozen** (`final_judged.csv` line {csv_row(OUT / 'final_judged.csv', model=model, retailer=ret, intent_id=iid)}) `{fj['outcome']}`"
          + (f"; round-3 override `{o3[0]['new_outcome']}`" if o3 else "") + f" (how: {fj['how']})"]
    fig(finding, f"outcome {iid[4:8]} {shop} {model}", fj["outcome"], f"results/scored_v2/final_judged.csv line {csv_row(OUT / 'final_judged.csv', model=model, retailer=ret, intent_id=iid)}")
    if (msg or "").strip():
        L += ["", f"- **Agent's final text, verbatim** (`{rel(OUT / fb.RUN_FILE[model].format(shop=shop))}`, column `message`; identical to the trace's final event):", "", bq(msg), ""]
    else:
        said = [e["content"] for e in fb.trace_events(rid) if e["event"] == "assistant" and (e.get("content") or "").strip()]
        L += ["", f"- **Agent's final text:** the structured answer's `message` field is empty (`{rel(OUT / fb.RUN_FILE[model].format(shop=shop))}`, column `message`). The agent's last free-text turn before the structured answer, verbatim from the trace (`harness/traces/{rid}.jsonl`, last `assistant` event with text; the trace keeps at most 2,048 bytes of it" + (" — **this text reaches that limit and may be cut**" if said and len(said[-1].encode()) >= 2040 else "") + "):", "",
              bq(said[-1] if said else "(the agent wrote no free text)"), ""]
    if isinstance(parsed, dict) and (parsed.get("claims") or parsed.get("constraints")):
        import json as _json
        L += ["- **The agent's own structured claims** (final answer JSON, verbatim):", "", "  ```json", "  " + _json.dumps({k: parsed.get(k) for k in ("claims", "constraints") if parsed.get(k)}, ensure_ascii=False, indent=1).replace("\n", "\n  "), "  ```", ""]
    if reasons:
        for s in reasons:
            assert s in msg, (rid, s)
        L += ["- **The sentence(s) in that text that give the reason for rejecting** (exact substrings of the text above):", ""] + [bq(s) for s in reasons] + [""]
    chosen = None
    if fj["decision"] == "answer" and fj["answer_url"]:
        chosen = D.rec_by_url(ret, fj["answer_url"])
        price = run["answer_price"] or (chosen or {}).get("price")
        L += [f"- **Product chosen:** {fj['answer_title']} — {fj['answer_url']} — price in the run file `{price}` EUR (saved record: `{(chosen or {}).get('price')}`)"]
        fig(finding, f"price of the chosen product {iid[4:8]} {shop} {model}", price, f"{rel(OUT / fb.RUN_FILE[model].format(shop=shop))} line {csv_row(OUT / fb.RUN_FILE[model].format(shop=shop), intent_id=iid)}, column answer_price")
    elif fj["decision"] == "answer":
        L += [f"- **Product chosen:** none matched to a page (answer_url empty, `id_unknown`); the run's `product_id` field is `{(fj.get('answer_title') or '')}`"]
    else:
        L += ["- **Product chosen:** none (decline)"]
    # fitting products
    fr = fit_rows(D, ret, iid)
    fr_frozen = D.fit_frozen.get((ret, iid), set())
    L += ["", f"- **Fitting product(s)** (the pair's round-3 fitting set, `round3_sensitivity.build_fit`; {len(fr)} saved record(s)" + (f"; the frozen set had {len(fr_frozen)}" if len(fr_frozen) != len(fr) else "") + "):"]
    if not fr:
        L += ["  - none: no known fitting product for this pair" + (" (the shop's saved catalogue holds no product of the type)" if fj["shop_sells_type"] != "y" else "")]
    sr = D.searches(rid, ret)
    opened = D.opened(rid)
    opened_ids = [i for _, i in opened]
    fit_ids = [r["id"] for _, r in fr]
    shown = sorted(fr, key=lambda x: (not any(h["id"] == x[1]["id"] for s in sr for h in s[3]), x[1]["title"]))
    for u, rec in shown[:max_fit]:
        L += [f"  - **{rec['title']}** — {rec['url']} — price `{rec['price']}` {rec['currency']} (saved record `{rec['id']}`)"]
        fig(finding, f"price of the fitting product {iid[4:8]} {shop}", rec["price"], f"saved record {rec['id']} ({rec['raw_path'] and rel(rec['raw_path'])})")
        L += rule_block(D, ret, iid, u, rec)
    if len(shown) > max_fit:
        L += [f"  - {len(shown) - max_fit} more fitting product(s), titles only: " + "; ".join(f"{r['title']} ({r['url']})" for _, r in shown[max_fit:])]
    # search evidence
    L += ["", f"- **Search evidence** (replayed results of the agent's {len(sr)} logged search call(s); a rank is the position in the result list, 1 = first):", "",
          "  | call | query | k | fitting product in the results (rank) | chosen product (rank) |", "  |---|---|---|---|---|"]
    for n, q, k, res, logged, complete in sr:
        ids = [h["id"] for h in res]
        fits = ", ".join(f"`{i}` rank {ids.index(i) + 1}" for i in fit_ids if i in ids) or "—"
        ch = (f"rank {ids.index(chosen['id']) + 1}" if chosen and chosen["id"] in ids else "—")
        L += [f"  | {n} | {q} | {k} | {fits} | {ch} |"]
        for i in fit_ids:
            if i in ids:
                fig(finding, f"rank of fitting `{i}` in call {n} ({iid[4:8]} {shop} {model})", ids.index(i) + 1, f"replay of the logged query, trace {rid}")
    L += [""]
    got = [i for i in fit_ids if any(i in [h['id'] for h in s[3]] for s in sr)]
    op = [i for i in fit_ids if i in opened_ids]
    L += [f"  Fitting product in any of the agent's searches: **{'yes (' + ', '.join(got) + ')' if got else 'no'}**. Opened with `get_product` (call numbers {[n for n, _ in opened]}): " +
          ("**the fitting product was opened** (`" + "`, `".join(op) + "`)" if op else ("**the fitting product was not opened**" if fit_ids else "n/a")) +
          ". Opened ids: " + (", ".join(f"`{i}`" + (f" ({D.recs[(ret, i)]['title']})" if (ret, i) in D.recs else "") for _, i in opened) or "none")]
    # judge
    L += ["", "- **Judge:**"]
    if fj["decision"] == "answer" and fj["answer_url"]:
        L += [f"  - final per-rule verdicts (`final_judged.csv`, column `constraints`): `{fj['constraints']}`"]
        for c in D.hard(iid):
            r = D.rule.get((ret, norm_url(fj["answer_url"]), iid, c["constraint"]))
            if r:
                where = locate(chosen, r["quote"]) if (chosen and r["quote"]) else []
                L += [f"  - `{c['constraint']}`: **{r['verdict']}** (first pass `{r['first']}`); quote " + (f'"{r["quote"]}"' if r["quote"] else "(none)") + (f" [{', '.join(where)}]" if where else (" [not found verbatim in the saved record]" if r["quote"] else "")) + f"  \n    reason: {r['reason']}  \n    source: `{r['src']}`"]
    elif fj["decision"] == "decline":
        L += [f"  - decline verdict `{fj['judge_verdict'] or '(none: ' + fj['how'] + ')'}` (how: {fj['how']}; filter hits {fj['n_filter_hits']}; judge tool calls {fj['tool_calls']}); candidate `{fj['judge_candidate_url']}`",
              f"  - quote: \"{fj['judge_quote']}\"", f"  - reason: {fj['judge_reason']}"]
    else:
        L += [f"  - `{fj['how']}`"]
    L += ["", "- **Owner's ruling:**"] + owner_block(D, model, ret, iid) + ([f"- owner note in the frozen file: {fj['owner_note']}"] if fj["owner_note"] else []) + [""]
    return "\n".join(L)
