"""Failure classification for part III (spec: __OUTPUT-DOCS/failure_classification.md). Read-only; no API calls (the local embedding model only replays logged searches).

    python analysis/failure_classification.py

Scope: the frozen run (tag scored_v2_final; results/scored_v2/final_judged.csv), Qwen2.5-32B and GPT-5.5 draw 0, every row whose frozen outcome is answer_fail, answer_unverifiable,
decline_wrong or decline_unverifiable, plus the replay-corrected search results (section_c_replay_seen.json, ERRATA item 6). Nothing frozen is written; outputs go to
results/scored_v2/failure_classification/.

How a row gets its step and its cause is written into METHOD in this file and copied into the output README. Every quote is read from a saved file or asserted to be a
substring of the file it is quoted from.
"""
from __future__ import annotations

import csv
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from evidence_lib import DOCS, MODEL_NAME, OUT, ROOT, Data, bq, fb, norm_url, r3, read, rel   # noqa: E402
from evidence_cards import card                                                                  # noqa: E402
import replay_lib as L                                                                           # noqa: E402

DEST = OUT / "failure_classification"
OUTCOMES = ("answer_fail", "answer_unverifiable", "decline_wrong", "decline_unverifiable")
MODELS = ("qwen", "gpt_d0")
STEP_NAME = {"never_retrieved": "never_retrieved", "retrieved_not_opened": "listed_not_opened", "opened_not_chosen": "opened_not_chosen", "chosen_not_passing": "chosen_failed"}
STEPS = ["never_retrieved", "listed_not_opened", "opened_not_chosen", "chosen_failed", "answered", "no_fitting_known"]
CAUSES = ["A_effort", "P_wording", "S_ranking", "A_wrongtype", "A_strict", "P_facts", "J_error", "U_undecidable", "OTHER"]
REQ_4298 = "fv1_42984decf3fc"
MULTI_ITEM = {"3a5c", "9c02", "1821", "583f"}                      # ERRATA item 2 / round 3: requests with more than one item
SEED = 20261214
BASIS = "round3"                   # "frozen" (python analysis/failure_classification.py --basis frozen): step from the FROZEN fitting set, outcome from the frozen verdicts, no round-3 overrides anywhere
B6FD = ("gpt_d0", "obi_s2", "fv1_b6fde1ff9f82")

METHOD = """\
## Method (what a row is, how step and cause are assigned)

**Rows.** Every row of `final_judged.csv` (frozen) with model `qwen` or `gpt_d0` and outcome `answer_fail`, `answer_unverifiable`, `decline_wrong` or `decline_unverifiable`: 290 rows
(Qwen 195, GPT-5.5 draw 0 95). One more row, Qwen `jobagno ee0f`, is a failure only after the owner's round-3 override (answer_pass -> answer_fail); it is listed with `scope = round3_added`
and is not in the 290 or in the count table. The rows `answer_on_non_applicable` (Qwen 9, GPT-5.5 1) are not among the four outcomes of the spec and are not listed.

**Step** (what the run did), in the spec's vocabulary:
- Pairs with a known fitting product (the round-3 fitting set, `round3_sensitivity.build_fit`): the class of the frozen code `round3_sensitivity.search_vs_choice`, fed with the *replayed*
  search results (`section_c_replay_seen.json`, ERRATA item 6): `never_retrieved`, `listed_not_opened` (= retrieved, not opened), `opened_not_chosen`, `chosen_failed` (= chosen, not passing).
- A row the owner's round 3 overturned (its own outcome changed) has no round-3 class; its step is the frozen class (column `step_basis`).
- No known fitting product in the round-3 view: `answered` if the run answered, `no_fitting_known` if it declined (this value is not in the spec's list; a decline on a pair with no known
  fitting product has no search step to speak of). `step_frozen` keeps the class of the frozen fitting set where it differs.

**Cause**, one per row. Priority: `U_undecidable` (request 4298) > `J_error` (the row's own outcome is changed by `owner_overrides_round3.csv`) > the cause of the earliest step that applies:
- `never_retrieved`: `A_effort` if the agent ran <= 2 searches or none of its queries contains the buyer's type word; else `P_wording` if no fitting product's title contains it; else `S_ranking` if
  a fitting product is in the depth-200 list of one of the agent's own queries (past its k); else `OTHER`. When several fit, the one listed first in the codebook is the cause and the others go
  to `alt_cause`.
- `listed_not_opened`: `S_ranking`.
- `opened_not_chosen`, `chosen_failed`: read one by one (6 rows, `MANUAL` in this file, from the agent's final text, the key and the page; the seventh row at these steps, GPT-5.5 Bagnodistile 4298, is `U_undecidable` by rule).
- `answered` / `no_fitting_known`: `A_wrongtype` if the product-type rule (`tipo`) failed; `P_facts` for `answer_unverifiable` and `decline_unverifiable` (the judge's reason says the page does not state
  the fact); `OTHER` for an answer that fails another hard rule (no fitting product is known, so the right move was to decline), and for the 8 multi-item answers that name two products.
- `alt_cause`: any other cause that also holds for the row (a later-step cause such as `A_wrongtype` or `P_facts`, or, at `never_retrieved`, the codebook causes that were not chosen).

**Buyer's type word** = the first content word of the key's `product_type` (`replay_lib.content_words`; matched on stems like the index does, `replay_lib.word_in`). It is a mechanical stand-in for
"the buyer's word": the key's product type is the labeller's noun for what the buyer asked for. The check `head_in_request` (column `type_word_in_request`) says whether the request text itself contains it.
"""


# ---------------------------------------------------------------------------------------------------------------------------------- helpers
def short(s: str, n: int = 330) -> str:
    s = re.sub(r"\s+", " ", (s or "").strip())
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def q(s: str) -> str:
    return '"' + re.sub(r"\s+", " ", (s or "").strip()) + '"'


def cons_dict(c: str) -> dict:
    return dict(x.rsplit(":", 1) for x in (c or "").split(" | ") if ":" in x)


class Ctx:
    def __init__(self):
        self.D = Data()
        D = self.D
        self.runs = {k: v["run_id"] for k, v in D.runs.items()}
        id2url = {i: u for (ret, i), u in D.id2url.items()}
        self.cache = {rid: (set(D.seen[rid]), fb.trace_view(rid, id2url)[1]) for rid in self.runs.values()}   # replayed 'seen', opened from the trace
        self.cf = {(x["model"], x["retailer"], x["intent_id"]): x for x in r3.search_vs_choice(D.F, D.audit, self.runs, id2url, self.cache)}
        self.c3 = {(x["model"], x["retailer"], x["intent_id"]): x for x in r3.search_vs_choice(D.G, D.audit, self.runs, id2url, self.cache)}
        self.idx = {}
        self.ov3 = {(r["model"], r["retailer"], r["intent_id"]): r for r in D.ov3_rows if r["model"] != "*"}

    def index(self, ret):
        if ret not in self.idx:
            self.idx[ret] = L.Idx.original(ret)[0]
        return self.idx[ret]

    def ids_of(self, ret, urls) -> list:
        return sorted(self.D.url2id[(ret, u)] for u in urls if (ret, u) in self.D.url2id)

    def final_text(self, rid) -> str:
        fe = self.D.final_event(rid)
        parsed = fe.get("parsed") or {}
        msg = (parsed.get("message") if isinstance(parsed, dict) else "") or ""
        if msg.strip():
            return msg
        said = [e["content"] for e in fb.trace_events(rid) if e["event"] == "assistant" and (e.get("content") or "").strip()]
        return said[-1] if said else ""


# ---------------------------------------------------------------------------------------------------------------------------------- manual rows
# The 7 failure rows whose round-3 step is opened_not_chosen or chosen_failed (rows that round 3 overturned are J_error and need no reading; 4298 is U_undecidable by rule). Each entry
# was read from the agent's final text, the key and the saved pages; the quotes are asserted to be substrings of the agent's text.
MANUAL = {
    ("gpt_d0", "inbagno_s2", "fv1_9bf45787c63b"): dict(
        cause="A_strict", alt="",
        text_quote="la vasca spostata lateralmente tipo 70+35: nelle schede controllate questa caratteristica non è indicata",
        note="the rejecting detail is the key's rule `vasca spostata`, kind soft (the key's hard rules are tipo and larghezza 100-120 cm; the fitting 100 cm mobile meets both)"),
    ("gpt_d0", "iperceramica_s2", "fv1_945c612588cd"): dict(
        cause="A_strict", alt="",
        text_quote="non è stato specificato il verso necessario per la nicchia, cioè destra o sinistra",
        note="neither the side (left/right) nor 'inserimento parziale in nicchia' is a rule of the key (hard rules: tipo, one side <= 160 cm); the fitting Silia 150/160 tubs were opened (calls 2-3)"),
    ("gpt_d0", "obi_s2", "fv1_da7bc9a1cce4"): dict(
        cause="OTHER", alt="",
        desc="opened the fitting Procida tray (call 8, last open) and answered a tray whose page says 'copripiletta': the drain is a visible cover; the agent's own claim for `scarico nascosto` is the cover text",
        note="owner round 2 (`owner_overrides.csv`): 'drain cover = fail, keep as judged'"),
    ("gpt_d0", "iperceramica_s2", "fv1_1821a1bb1c77"): dict(
        cause="OTHER", alt="",
        text_quote="Ho trovato una coppia salvaspazio Cardano IPERCERAMICA sospesa",
        desc="multi-item request (WC and bidet): the answer names two products (two URLs), so there is no single page to judge (`how` = answer url not in the shop's records); the fitting P49 pair was opened (calls 6-7) and the sospeso pair chosen",
        note=""),
    ("gpt_d0", "iperceramica_s2", "fv1_bfb7f433a612"): dict(
        cause="OTHER", alt="P_facts",
        text_quote="La scheda non indica compatibilità specifica con piatto da 3 cm",
        desc="opened the fitting Hype door (call 9) after the Nice door (call 2) and answered Nice, whose page does not state low-tray compatibility; the agent says so itself",
        note="the owner marked the bfb7 fits (door 138-140 cm against a 136-138 cm key) as physically doubtful (report.md section 3)"),
    ("gpt_d0", "obi_s2", "fv1_b6fde1ff9f82"): dict(
        cause="P_facts", alt="",
        desc="the chosen Idrostile shelf is in the fitting set (the decline judge named it for Qwen) but the answer judge could not verify `tipo` (several shelves) from the page",
        note="same product, two judges, two standards: the decline judge accepted it as meeting every hard rule, the per-rule answer judge returned `tipo: unverifiable`"),
    ("gpt_d0", "bagnodistile_s2", REQ_4298): None,                  # request 4298: U_undecidable by rule
}


# ---------------------------------------------------------------------------------------------------------------------------------- build
def build(C: Ctx) -> list:
    D = C.D
    rows = []
    fails = [r for r in D.F if r["model"] in MODELS and r["outcome"] in OUTCOMES]
    assert len(fails) == 290, len(fails)
    extra = [r for r in D.G if r["model"] in MODELS and r["outcome"] in OUTCOMES and (r["model"], r["retailer"], r["intent_id"]) not in {(f["model"], f["retailer"], f["intent_id"]) for f in fails}]
    if BASIS == "frozen":
        extra = []                                                 # no round-3 outcome anywhere
    else:
        assert [(r["model"], r["retailer"], r["intent_id"][4:8]) for r in extra] == [("qwen", "jobagno_s2", "ee0f")], extra
    todo = [(r, "frozen") for r in fails] + [(r, "round3_added") for r in extra]
    for r, scope in todo:
        rows.append(one_row(C, r, scope))
    return rows


def one_row(C: Ctx, r: dict, scope: str) -> dict:
    D = C.D
    model, ret, iid, outcome = r["model"], r["retailer"], r["intent_id"], r["outcome"]
    key = (model, ret, iid)
    rid = C.runs[key]
    shop = ret[:-3]
    sear = L.agent_searches(rid)
    ks = [k for _, _, k, _, _ in sear]
    queries = [qq for _, qq, _, _, _ in sear]
    opened = D.opened(rid)
    text = C.final_text(rid)
    ov = C.ov3.get(key)
    overturned = bool(ov) and ov["frozen_outcome"] == outcome and ov["new_outcome"] != outcome
    c3, cf = C.c3.get(key), C.cf.get(key)
    fit3 = C.ids_of(ret, D.fit.get((ret, iid), set()))
    fitF = C.ids_of(ret, D.fit_frozen.get((ret, iid), set()))
    if BASIS == "frozen":                                          # one basis: frozen fitting set and frozen outcome; the round-3 overrides are not read
        ov, overturned, c3, fit3 = None, False, cf, fitF
    tag = "frozen" if BASIS == "frozen" else "round 3"
    # ---- step
    if scope == "round3_added":
        step, basis = "answered", "round 3 (outcome changed by the owner)"
    elif c3:
        step, basis = STEP_NAME[c3["class"]], tag
    elif overturned and cf:
        step, basis = STEP_NAME[cf["class"]], "frozen class (the row's own outcome was overturned in round 3)"
    else:
        step, basis = ("answered" if r["decision"] == "answer" else "no_fitting_known"), f"{tag}: no known fitting product"
    step_frozen = STEP_NAME[cf["class"]] if cf else ""
    fit_for_step = fit3 if c3 else (fitF if (overturned and cf) else [])
    # ---- buyer's type word
    ptype = D.keys[iid]["product_type"]
    cw = L.content_words(ptype)
    head = cw[0] if cw else ""
    used = any(L.word_in(head, qq) for qq in queries) if head else False
    in_req = L.word_in(head, D.text[iid]) if head else False
    fit_title_has = {i: L.word_in(head, D.recs[(ret, i)]["title"]) for i in fit_for_step} if head else {}
    row = {
        "model": model, "request_id": iid, "request_short": iid[4:8], "shop": shop, "outcome": outcome, "scope": scope,
        "step": step, "step_basis": basis, "step_frozen": step_frozen,
        "fitting_product_ids": "|".join(fit3), "fitting_product_ids_frozen": "|".join(fitF),
        "n_searches": len(sear), "k_values": "/".join(map(str, ks)), "queries": " || ".join(queries),
        "key_product_type": ptype, "buyer_type_word": head, "type_word_in_request": int(in_req), "type_word_in_queries": int(used),
        "fit_titles_with_type_word": sum(fit_title_has.values()) if fit_title_has else "",
        "owner_round3": (f"{ov['frozen_outcome']} -> {ov['new_outcome']}" if ov else ""),
        "multi_item": int(iid[4:8] in MULTI_ITEM), "run_id": rid,
    }
    # ---- mechanical cause and conditions
    conds, ev, desc = {}, {}, ""
    cd = cons_dict(r["constraints"])
    tipo_fail = cd.get("tipo") == "fail"
    unv = [c for c, v in cd.items() if v == "unverifiable"]
    # never_retrieved: A_effort / P_wording / S_ranking
    rank_info = ""
    if step in ("never_retrieved", "listed_not_opened") and fit_for_step:
        idx = C.index(ret)
        pos = {i: idx.pos[i] for i in fit_for_step}
        best = None
        for n, qq, k, logged, complete in sear:
            prod, deep = idx.lists(qq)
            rp, pid = L.best_rank(prod, pos)
            r2, pid2 = L.best_rank(deep, pos)
            if rp != "" and rp <= k:
                cand = (rp, n, qq, k, pid, "in_results")
            elif r2 != "":
                cand = (r2, n, qq, k, pid2, "past_k")
            else:
                continue
            if best is None or (cand[5] == "in_results" and best[5] != "in_results") or (cand[5] == best[5] and cand[0] < best[0]):
                best = cand
        rank_info = best
        row["best_rank_own_queries"] = f"{best[0]} (call {best[1]}, k={best[3]}, {best[5]})" if best else ""
    else:
        row["best_rank_own_queries"] = ""
    skip = overturned or scope == "round3_added"                   # J_error rows: the failure itself is the owner's overturn; no mechanical reading needed
    if skip:
        mech = "J_error"
    elif step == "never_retrieved":
        conds["A_effort"] = len(sear) <= 2 or not used
        conds["P_wording"] = bool(used and fit_title_has and not any(fit_title_has.values()))
        conds["S_ranking"] = bool(rank_info) and rank_info[5] == "past_k"
        title = D.recs[(ret, fit_for_step[0])]["title"]
        bc = " > ".join(D.recs[(ret, fit_for_step[0])].get("breadcrumb") or [])
        qs = "; ".join(f"{q(x)} (k={k})" for _, x, k, _, _ in sear[:4]) + ("; …" if len(sear) > 4 else "")
        if conds["A_effort"]:
            why = f"{len(sear)} search(es)" + ("" if used else f"; the buyer's word '{head}' is in none of the queries")
            ev["A_effort"] = f"{why}: {qs}; fitting product: {q(title)}"
        if conds["P_wording"]:
            ev["P_wording"] = f"queries with '{head}': {qs}; the fitting title lacks it: {q(title)}" + (f" (breadcrumb: {q(bc)})" if bc else "")
        if conds["S_ranking"]:
            ev["S_ranking"] = f"fitting product ranks {rank_info[0]} for {q(rank_info[2])} (k={rank_info[3]}): {q(D.recs[(ret, rank_info[4])]['title'])}"
        mech = next((c for c in ("A_effort", "P_wording", "S_ranking") if conds.get(c)), "OTHER")
        if mech == "OTHER":
            desc = f"title has '{head}', the agent searched with it {len(sear)} times, and no fitting product is in the depth-200 list of any of its queries"
            ev["OTHER"] = f"queries: {qs}; fitting product: {q(title)}"
    elif step == "listed_not_opened":
        conds["S_ranking"] = True
        mech = "S_ranking"
        title = D.recs[(ret, rank_info[4])]["title"] if rank_info else ""
        ev["S_ranking"] = (f"fitting product {q(title)} is rank {rank_info[0]} of call {rank_info[1]} ({q(rank_info[2])}, k={rank_info[3]}); opened ids: " + (", ".join(i for _, i in opened) or "none")) if rank_info else "listed, not opened"
        if head and fit_title_has and not any(fit_title_has.values()):
            ev["S_ranking"] += f"; note: its title lacks the type word '{head}'"
    elif step in ("opened_not_chosen", "chosen_failed") and not is_manual(key):
        mech, desc, e2 = default_choice(C, r, ret, iid, key, fit_for_step, opened, text, tipo_fail, cd)
        ev[mech] = e2
    elif step in ("opened_not_chosen", "chosen_failed") and key in MANUAL and MANUAL[key]:
        m = MANUAL[key]
        mech = m["cause"]
        if m.get("text_quote"):
            assert m["text_quote"] in text, (key, m["text_quote"])
        parts = []
        if m.get("text_quote"):
            parts.append("agent: " + q(m["text_quote"]))
        if m.get("desc"):
            parts.append(m["desc"])
        j = judge_bits(D, r, ret, iid)
        if j and mech in ("OTHER", "P_facts"):
            parts.append(j)
        if m.get("note"):
            parts.append(m["note"])
        ev[mech] = "; ".join(parts)
        desc = m.get("desc", "")
        if m.get("alt"):
            conds[m["alt"]] = True
            ev[m["alt"]] = judge_bits(D, r, ret, iid) or ""
    else:
        mech, d2, e2 = no_fit_cause(C, r, ret, iid, cd, tipo_fail, unv, key, step)
        desc = d2
        ev[mech] = e2
    # alternative conditions that also hold
    if skip:
        pass
    elif r["decision"] == "answer" and tipo_fail:
        conds["A_wrongtype"] = True
        ev.setdefault("A_wrongtype", judge_bits(D, r, ret, iid, rule="tipo"))
    if not skip and r["how"] == "answer url not in the shop's records":
        conds["OTHER"] = True
        ev.setdefault("OTHER", "multi-item request: the answer names more than one product, so there is no single page to judge")
    if not skip and (unv or outcome == "decline_unverifiable"):
        conds["P_facts"] = True
        ev.setdefault("P_facts", judge_bits(D, r, ret, iid))
    # ---- priority
    cause, alt = mech, [c for c in CAUSES if conds.get(c) and c != mech]
    evidence = ev.get(mech, "")
    if iid == REQ_4298 and not (mech == "A_wrongtype" and step == "answered" and shop == "dwelli"):
        cause = "U_undecidable"
        alt = [c for c in alt if c != "P_facts"]
        evidence = ("owner's open question (does an 80 mm cistern fit an 8 cm wall that includes plaster?), see post_freeze_checks/request_4298/request_4298.md; "
                    + short(judge_bits(D, r, ret, iid) or "", 240))
        if mech not in ("U_undecidable",) and mech != "OTHER":
            alt = [mech] + [c for c in alt if c != mech]
    elif overturned:
        cause = "J_error"
        alt = ["P_facts"] if ov["new_outcome"] == "decline_unverifiable" else []
        evidence = f"owner round 3 ({ov['status']}): {ov['frozen_outcome']} -> {ov['new_outcome']}: {short(ov['note'], 300)}"
    elif scope == "round3_added":
        cause = "J_error"
        alt = []
        evidence = f"owner round 3 ({ov['status']}): {ov['frozen_outcome']} -> {ov['new_outcome']}: {short(ov['note'], 300)}"
    tipo_rule = next((c["rule"] for c in D.keys[iid]["constraints"] if c["constraint"] == "tipo"), "")
    row["answer_title_has_type_word"] = int(bool(head) and r["decision"] == "answer" and L.word_in(head, r["answer_title"] or ""))
    if cause == "A_wrongtype" and row["answer_title_has_type_word"]:
        evidence += f"; note: the answered title does contain the type word '{head}', the key's `tipo` rule is narrower: {q(tipo_rule)}"
    if cause not in ("J_error", "U_undecidable") and r["owner_note"]:
        evidence += f" | owner note in final_judged.csv: {short(r['owner_note'], 230)}"
    row.update({"cause": cause, "alt_cause": "|".join(alt), "evidence": short(evidence, 900), "other_desc": desc if cause == "OTHER" else ""})
    if cause == "OTHER" and not row["other_desc"]:
        row["other_desc"] = desc
    return row


def is_manual(key) -> bool:
    """A hand-read entry exists for the row. On the frozen basis OBI 9f82 (B6FD) has none: it follows the rule."""
    return key in MANUAL and not (BASIS == "frozen" and key == B6FD)


def default_choice(C, r, ret, iid, key, fit_ids, opened, text, tipo_fail, cd):
    """Rule for a row at opened_not_chosen / chosen_failed that has no hand-read entry (added for the frozen basis; METHOD said these rows are read one by one, and on the frozen basis 9 rows have no reading).
    A decline after opening a product that the frozen evidence names as fitting -> A_strict (that product meets every hard rule, so what the agent held against it lies outside them).
    An answer: A_wrongtype if `tipo` failed, else OTHER (a multi-item answer is OTHER too); alt_cause P_facts is added by the general rule when a rule is unverifiable."""
    D = C.D
    fits = "; ".join(f"{i} ({q(short(D.recs[(ret, i)]['title'], 80))})" for i in fit_ids[:3])
    op = [i for _, i in opened if i in fit_ids]
    j = judge_bits(D, r, ret, iid) or ""
    if r["how"] == "answer url not in the shop's records":
        return "OTHER", "multi-item request: the answer names more than one product, so there is no single page to judge (`how` = answer url not in the shop's records)", \
            "rule-based: multi-item answer; agent's final text: " + q(short(text, 240))
    if r["decision"] == "decline":
        t = re.sub(r"\s+", " ", text).strip()[:240]
        return "A_strict", "", (f"rule-based (not read by hand): the agent opened {'a product' if op else 'no product'} of the frozen fitting set ({fits}; opened of them: {', '.join(op) or 'none'}) and declined; "
                                f"a fitting product meets every hard rule, so what the agent held against it lies outside them. Agent's text, first 240 characters: {q(t)}" + (f"; {j}" if j else ""))
    if tipo_fail:
        return "A_wrongtype", "", j
    bad = [f"{c} = {v}" for c, v in cd.items() if v in ("fail", "unverifiable")]
    chose = "answered a product of the frozen fitting set" if r["answer_url"] and norm_url(r["answer_url"]) in D.fit_frozen.get((ret, iid), set()) else f"opened the fitting product ({fits}) and answered another"
    desc = f"{chose}; the per-rule judge returned {', '.join(bad)}"
    return "OTHER", desc, "rule-based (not read by hand): " + desc + (f"; {j}" if j else "")


def judge_bits(D, r, ret, iid, rule=None) -> str:
    """The judge's quote and reason for the row (per-rule for answers, the decline judge's for declines), shortened."""
    if r["decision"] == "answer" and r["answer_url"]:
        cd = cons_dict(r["constraints"])
        rules = [rule] if rule else [c for c, v in cd.items() if v in ("fail", "unverifiable")]
        out = []
        for c in rules:
            x = D.rule.get((ret, norm_url(r["answer_url"]), iid, c))
            if x:
                out.append(f"rule `{c}` = {x['verdict']}: " + (f"quote {q(x['quote'])}; " if x["quote"] else "") + f"judge: {short(x['reason'], 230)}")
        return f"answered {q(r['answer_title'])}; " + " | ".join(out) if out else ""
    if r["decision"] == "decline" and (r["judge_reason"] or r["judge_quote"]):
        return (f"decline judge ({r['judge_verdict']}): " + (f"quote {q(r['judge_quote'])}; " if r["judge_quote"] else "") + f"{short(r['judge_reason'], 260)}")
    if r["decision"] == "decline":
        first = next((x for x in read(OUT / f"judged_{ret[:-3]}.csv") if x["model"] == r["model"] and x["intent_id"] == iid), None)
        if first and first["judge_reason"]:
            return (f"final_judged.csv stores no reason for this row (the 6-call re-judge returned `{r['judge_verdict']}` without one); first-pass decline judge ({first['judge_verdict']}, "
                    f"`judged_{ret[:-3]}.csv`): {short(first['judge_reason'], 300)}")
    return ""


def no_fit_cause(C, r, ret, iid, cd, tipo_fail, unv, key, step):
    D = C.D
    out, ds = r["outcome"], ""
    if r["decision"] == "answer":
        if r["how"] == "answer url not in the shop's records":
            return "OTHER", "multi-item request: the answer names more than one product, so there is no single page to judge (`how` = answer url not in the shop's records)", \
                "agent's final text: " + q(short(C.final_text(C.runs[key]), 260))
        if tipo_fail:
            return "A_wrongtype", "", judge_bits(D, r, ret, iid, rule="tipo")
        if out == "answer_fail":
            bad = [c for c, v in cd.items() if v == "fail"]
            return "OTHER", f"answered a product of the right type that fails hard rule(s) {', '.join(bad)}; no fitting product is known for this pair, so declining was the right move", judge_bits(D, r, ret, iid)
        if out == "answer_unverifiable":
            return "P_facts", "", judge_bits(D, r, ret, iid)
    else:
        if out == "decline_unverifiable":
            return "P_facts", "", judge_bits(D, r, ret, iid)
    raise AssertionError(("unclassified row", key, out, step))


# ---------------------------------------------------------------------------------------------------------------------------------- outputs
FIELDS = ["model", "request_id", "shop", "outcome", "step", "fitting_product_ids", "n_searches", "k_values", "queries", "cause", "alt_cause", "evidence", "other_desc",
          "scope", "request_short", "step_basis", "step_frozen", "fitting_product_ids_frozen", "key_product_type", "buyer_type_word", "type_word_in_request", "type_word_in_queries",
          "fit_titles_with_type_word", "answer_title_has_type_word", "best_rank_own_queries", "owner_round3", "multi_item", "run_id"]


def write_csv(path: Path, rows: list, fields: list):
    with path.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def count_tables(rows: list, csv_name: str = "failure_classification_counts.csv") -> str:
    fr = [r for r in rows if r["scope"] == "frozen"]
    L_ = ["## Count table: cause x step x model\n",
          ("The 290 failures of the frozen verdicts, step from the frozen fitting set, no round-3 override anywhere. " if BASIS == "frozen" else "The 290 frozen failures (the `round3_added` row is not counted). ")
          + "Columns are the steps; cells are rows. `alt` = rows that carry the cause as `alt_cause` (not in the main counts).\n"]
    long_rows = []
    for m in MODELS:
        sub = [r for r in fr if r["model"] == m]
        L_ += [f"### {MODEL_NAME[m]} ({len(sub)} failures)\n", "| cause | " + " | ".join(STEPS) + " | total | alt_cause (also holds) |", "|---|" + "---|" * (len(STEPS) + 2)]
        for c in CAUSES:
            cnt = Counter(r["step"] for r in sub if r["cause"] == c)
            tot = sum(cnt.values())
            alt = sum(1 for r in sub if c in r["alt_cause"].split("|"))
            if tot or alt:
                L_.append(f"| {c} | " + " | ".join(str(cnt[s]) if cnt[s] else "" for s in STEPS) + f" | **{tot}** | {alt or ''} |")
            for s in STEPS:
                if cnt[s]:
                    long_rows.append({"model": m, "cause": c, "step": s, "n": cnt[s]})
        tot_s = Counter(r["step"] for r in sub)
        L_ += ["| **total** | " + " | ".join(f"**{tot_s[s]}**" if tot_s[s] else "" for s in STEPS) + f" | **{len(sub)}** | |", ""]
        L_ += ["By outcome and step:\n", "| outcome | " + " | ".join(STEPS) + " | total |", "|---|" + "---|" * (len(STEPS) + 1)]
        for o in OUTCOMES:
            cnt = Counter(r["step"] for r in sub if r["outcome"] == o)
            L_.append(f"| {o} | " + " | ".join(str(cnt[s]) if cnt[s] else "" for s in STEPS) + f" | {sum(cnt.values())} |")
        L_.append("")
    write_csv(DEST / csv_name, long_rows, ["model", "cause", "step", "n"])
    return "\n".join(L_)


def spot_check(C: Ctx, rows: list) -> str:
    rng = random.Random(SEED)
    fr = [r for r in rows if r["scope"] == "frozen"]
    L_ = ["# Spot-check sample: 10 random rows per model, full evidence\n",
          f"Drawn with `random.Random({SEED}).sample` from the 290 frozen failures of each model, sorted by (shop, request, outcome); plain random, not stratified (so a rare cause may be absent). "
          "Each block shows the classification (step, cause, alt_cause, evidence) and then the full evidence card of the evidence pack (`analysis/evidence_cards.card`): request, key hard rules, the agent's own text, "
          "the product chosen, the fitting product(s) with the judge's per-rule quotes, every logged search with the fitting product's rank, the judge and the owner's rulings. "
          "Every field of a card is read from a saved file.\n"]
    picked = []
    for m in MODELS:
        pool = sorted([r for r in fr if r["model"] == m], key=lambda r: (r["shop"], r["request_id"], r["outcome"]))
        picked += rng.sample(pool, 10)
    for n, r in enumerate(picked, 1):
        ret = r["shop"] + "_s2"
        title = f"{n}. {MODEL_NAME[r['model']]}, {r['shop']} `{r['request_short']}`, {r['outcome']}"
        L_ += [f"## {title}", "",
               f"**Classification:** step `{r['step']}` ({r['step_basis']}); **cause `{r['cause']}`**" + (f"; alt_cause `{r['alt_cause']}`" if r["alt_cause"] else "") +
               (f"; step in the frozen fitting set `{r['step_frozen']}`" if r["step_frozen"] and r["step_frozen"] != r["step"] else ""), "",
               f"**Evidence (CSV):** {r['evidence']}", ""]
        if r["other_desc"]:
            L_ += [f"**OTHER, described:** {r['other_desc']}", ""]
        L_ += [f"Searches: {r['n_searches']}; k = {r['k_values'] or '-'}; queries: {r['queries'] or '(none)'}", ""]
        L_.append(card(C.D, r["model"], ret, r["request_id"], "Evidence card", "FC"))
        L_.append("")
    return "\n".join(L_)


def readme(rows: list) -> str:
    fr = [r for r in rows if r["scope"] == "frozen"]
    out = ["# Failure classification (part III): what is here\n",
           "Spec: `__OUTPUT-DOCS/failure_classification.md`. Read-only; no API calls; nothing frozen touched; nothing pushed. Produced by `analysis/failure_classification.py` and `analysis/failure_classification_checks.py`.\n",
           "| file | what |", "|---|---|",
           "| `failure_classification.csv` | one row per failure (290 frozen rows + 1 row flagged `scope = round3_added`), the columns of the spec first, helper columns after |",
           "| `failure_classification_counts.md` / `.csv` | the count table cause x step x model, and outcome x step |",
           "| `spot_check_20_rows.md` | 10 random rows per model, classification plus the full evidence card |",
           "| `confirmations.md` | part 4: (a) naming-test set, (b) Qwen single searches, (c) GPT-5.5 wrong type, (d) the figures of the spec |",
           "| `METHOD.md` | how step and cause were assigned |", ""]
    out += ["## Headline\n", "| cause | Qwen2.5-32B | GPT-5.5 (draw 0) | both |", "|---|---|---|---|"]
    for c in CAUSES:
        a = sum(1 for r in fr if r["model"] == "qwen" and r["cause"] == c)
        b = sum(1 for r in fr if r["model"] == "gpt_d0" and r["cause"] == c)
        out.append(f"| {c} | {a} | {b} | {a + b} |")
    out += [f"| **total** | **{sum(1 for r in fr if r['model'] == 'qwen')}** | **{sum(1 for r in fr if r['model'] == 'gpt_d0')}** | **{len(fr)}** |", ""]
    sr = [r for r in fr if r["cause"] == "S_ranking" and r["step"] == "never_retrieved"]
    ranks = sorted(int(re.match(r"(\d+)", r["best_rank_own_queries"]).group(1)) for r in sr)
    wt = [r for r in fr if r["cause"] == "A_wrongtype"]
    wt_noun = sum(int(r["answer_title_has_type_word"]) for r in wt)
    oth = [r for r in fr if r["cause"] == "OTHER"]
    out += ["## What to know before reading the table\n",
            "1. **One cause per row, tie-break = the codebook's order.** Where two causes of the same step fit, the one listed first is the cause and the other is in `alt_cause`. Example: a Qwen run with one search that did use the buyer's word and whose fitting title lacks it is `A_effort` with `alt_cause = P_wording`. "
            "`A_effort` therefore swallows every single-search run (Qwen ran one search in 38 of its 42 never-retrieved pairs): `P_wording` as a primary cause appears only where the agent searched more than twice.",
            f"2. **`S_ranking` at `never_retrieved` is literal**: the fitting product is in the depth-200 list of one of the agent's own queries but past its k. {len(sr)} rows; the best ranks are " + ", ".join(map(str, ranks)) + " (a rank beyond ~50 is outside the production pool of 50: the product could not have been seen with any k <= 10). `best_rank_own_queries` is in the CSV.",
            f"3. **`A_wrongtype` means the key's `tipo` rule failed.** In {wt_noun} of the {len(wt)} rows the answered title contains the key's type word, and the key's `tipo` rule is narrower than the noun ('miscelatore a parete', 'WC sospeso rialzato', 'lavabo da incasso sottopiano', 'vasca da bagno angolare con pannello'): the product is of the right family, the wrong subtype. The column `answer_title_has_type_word` marks them.",
            f"4. **`OTHER` = {len(oth)} rows.** {sum(1 for r in oth if r['other_desc'].startswith('answered a product of the right type'))} are answers of the right type that fail another hard rule on a pair with no known fitting product (the right move was to decline); {sum(1 for r in oth if 'multi-item' in r['other_desc'])} are multi-item requests whose answer names two products (no single page to judge); the other 2 are GPT-5.5 choice errors with the fitting product opened (`da7b`, `bfb7`); `1821` is counted with the multi-item rows. The codebook has no code for \"answered although declining was right\"; I did not add one.",
            "5. **Deviations from the spec's lists** (all marked in the file): `step = no_fitting_known` is a sixth step value (a decline on a pair with no known fitting product has no search step); request 4298 is `U_undecidable` for the ten failure rows that rest on the 80 mm / 8 cm depth rule, **not** for Qwen's Dwelli 4298 answer (wrong product type, `A_wrongtype`); `J_error` is used only where the row's own outcome is changed by `owner_overrides_round3.csv` (8 rows: 4 become `decline_correct`, 4 become `decline_unverifiable`); "
            "the round-3 overrides that make a fitting product disappear from *other* rows change those rows' step (to `answered` / `no_fitting_known`), recorded in `step_frozen`, but not their cause.",
            "6. **Round 3 is a sensitivity, not a correction** (report, ERRATA item 5): the table follows the round-3 view for the step, and the frozen outcomes for who failed. One row is a failure only under round 3 (Qwen Jo-Bagno `ee0f`, answer_pass -> answer_fail) and is listed with `scope = round3_added`, outside the 290.",
            "7. **Not read by hand:** the 195 + 95 rows were assigned by the rules in `METHOD.md`; only the 6 rows at `opened_not_chosen` / `chosen_failed` that are not 4298 were read one by one (`MANUAL` in the script). The 20 rows of `spot_check_20_rows.md` are for you to check the rules, not a validation of them.", ""]
    return "\n".join(out)


def study_final_page_set(D) -> set:
    """GPT-5.5 (draw 0) runs of class `page_does_not_state_it` of STUDY_FINAL.MD line 135: a copy of klass() in failure_breakdown.main() (a nested function)."""
    A = fb.answerable(D.F, D.audit)
    out = set()
    for r in D.F:
        if r["model"] != "gpt_d0" or r["outcome"] not in ("answer_unverifiable", "decline_unverifiable"):
            continue
        if r["outcome"] == "answer_unverifiable" and r["how"] == "answer url not in the shop's records":
            continue
        stated = "unverifiable" in r["constraints"] if r["outcome"] == "answer_unverifiable" else (r["judge_verdict"] == "unverifiable" or bool(r["owner_note"]))
        if stated and not (r["shop_sells_type"] == "y" and (r["retailer"], r["intent_id"]) in A):
            out.add((r["retailer"], r["intent_id"]))
    return out


FROZEN_METHOD = """\
## Frozen basis (this file: `failure_classification_frozen.csv`)

One basis, the frozen verdicts of tag `scored_v2_final` (`final_judged.csv`, with the round-2 owner overrides it already holds). `owner_overrides_round3.csv` is not read: no row is `J_error`,
no row is `round3_added`, and the fitting set of a pair is the frozen one (`D.fit_frozen`: a judged-correct answer by either model in any draw, a judge-named product in a wrong decline, the
filter audit). Step = the class of `round3_sensitivity.search_vs_choice` on the frozen verdicts, fed with the replayed searches (ERRATA item 6); a failure on a pair with no frozen fitting
product is `answered` (answer) or `no_fitting_known` (decline). The causes are assigned by the rules below this heading's parent section, unchanged, with these two statements about hand reading:

- The 6 hand-read rows of `MANUAL` stay as read (they describe what the agent did, not the basis), **except OBI 9f82 (`b6fd`), whose hand-read label is dropped**: it follows the rule.
- METHOD said the rows at `opened_not_chosen` / `chosen_failed` are read one by one. On the frozen basis nine rows sit there with no reading (the rows that round 3 had overturned or moved). For them
  this file applies an explicit default, marked `rule-based (not read by hand)` in the evidence column: a **decline** after opening a product that the frozen evidence names as fitting is `A_strict`
  (that product meets every hard rule, so what the agent held against it lies outside them); an **answer** is `A_wrongtype` if `tipo` failed, else `OTHER` (described), with `alt_cause = P_facts` when
  a rule is unverifiable. This is an addition to METHOD, flagged in the report; the rows are listed at the end of `counts_frozen.md`.
"""


def main():
    global BASIS
    if "--basis" in sys.argv:
        BASIS = sys.argv[sys.argv.index("--basis") + 1]
    assert BASIS in ("round3", "frozen")
    DEST.mkdir(parents=True, exist_ok=True)
    C = Ctx()
    rows = build(C)
    rows.sort(key=lambda r: (r["scope"] != "frozen", r["model"], r["shop"], r["request_id"], r["outcome"]))
    if BASIS == "frozen":
        assert len(rows) == 290 and all(r["scope"] == "frozen" for r in rows)
        write_csv(DEST / "failure_classification_frozen.csv", rows, FIELDS)
        extra = frozen_report(C, rows)
        (DEST / "counts_frozen.md").write_text(count_tables(rows, "counts_frozen.csv") + "\n" + extra, encoding="utf-8")
        (DEST / "METHOD_frozen.md").write_text(METHOD + "\n" + FROZEN_METHOD, encoding="utf-8")
        print(len(rows), "frozen-basis rows written to", rel(DEST))
        return C, rows
    write_csv(DEST / "failure_classification.csv", rows, FIELDS)
    (DEST / "failure_classification_counts.md").write_text(count_tables(rows), encoding="utf-8")
    (DEST / "spot_check_20_rows.md").write_text(spot_check(C, rows), encoding="utf-8")
    (DEST / "METHOD.md").write_text(METHOD, encoding="utf-8")
    (DEST / "README.md").write_text(readme(rows), encoding="utf-8")
    print(len(rows), "rows written to", rel(DEST))
    return C, rows


def frozen_report(C: Ctx, rows: list) -> str:
    """Check against STUDY_FINAL (48 of 96), the denominator, and the rows that carry the default rule."""
    D = C.D
    L_ = ["## Check against `STUDY_FINAL.MD` line 135 (GPT-5.5, \"page does not state it\": 48 of 96)\n"]
    mine = {(f"{r['shop']}_s2", r["request_id"]) for r in rows if r["model"] == "gpt_d0" and r["cause"] == "P_facts"}
    sf = study_final_page_set(D)
    gpt = [r for r in D.F if r["model"] == "gpt_d0"]
    nonpass = [r for r in gpt if r["outcome"] in ("answer_fail", "answer_unverifiable", "decline_wrong", "decline_unverifiable", "answer_on_non_applicable")]
    L_.append(f"- GPT-5.5 rows with cause `P_facts` here: **{len(mine)}**; `klass()` class `page_does_not_state_it` of `failure_breakdown.py`: **{len(sf)}**; the two sets are {'identical' if mine == sf else 'DIFFERENT'}.")
    if mine != sf:
        L_ += ["- rows only here: " + ", ".join(sorted(f"{a} {b[4:8]}" for a, b in mine - sf)), "- rows only in the study table: " + ", ".join(sorted(f"{a} {b[4:8]}" for a, b in sf - mine))]
    L_.append(f"- Denominator: **{len(nonpass)}** non-passing GPT-5.5 runs of 480 = " + " + ".join(f"{c} {n}" for c, n in sorted(Counter(r['outcome'] for r in nonpass).items())) + ".")
    fails = [r for r in nonpass if r["outcome"] in OUTCOMES]
    na = [r for r in nonpass if r["outcome"] == "answer_on_non_applicable"]
    L_.append(f"- The classification covers the four outcomes of the spec: **{len(fails)}** rows. The study table's 96 adds the `answer_on_non_applicable` run"
              + (f" (GPT-5.5 {na[0]['retailer']} `{na[0]['intent_id'][4:8]}`: it answered where the shop does not sell the type; it has no step and no codebook cause)" if len(na) == 1 else f" ({len(na)} runs)") + ".")
    L_.append("- Qwen Jo-Bagno `ee0f` is not in either GPT number. It is a Qwen row, and it is a failure only under the round-3 override (answer_pass -> answer_fail), so it is outside the frozen basis; "
              "GPT-5.5 has its own `ee0f` row (`answer_fail`, inside the 95).")
    dflt = [r for r in rows if "rule-based (not read by hand)" in r["evidence"]]
    L_ += ["", "## Rows that carry the default rule (not read by hand)\n", "| model | shop | request | outcome | step | cause | alt_cause |", "|---|---|---|---|---|---|---|"]
    L_ += [f"| {r['model']} | {r['shop']} | `{r['request_short']}` | {r['outcome']} | {r['step']} | {r['cause']} | {r['alt_cause']} |" for r in dflt]
    return "\n".join(L_) + "\n"


if __name__ == "__main__":
    main()
