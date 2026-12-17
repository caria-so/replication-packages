"""SHA-256 of every frozen file that is NOT in the release, so a reader who is later given access can verify it.

    python release/part3/analysis/hash_withheld.py [--raw | --raw-only | --postfreeze-only]       (run from the repository root; read only)

Writes release/part3/hashes/: requests.csv (request id, sha256 of its text), inputs_sha256.txt, keys_sha256.txt, records_sha256.txt (saved catalogue records, 8 shops),
index_sha256.txt (search indexes), traces_sha256.txt (agent traces), raw_pages_sha256.txt (saved HTML of the 8 shops; only with --raw, 46 GB).
Format of the .txt files: '<sha256>  <path relative to the repository root>' in sorted path order, like FROZEN.txt.
"""
import hashlib
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
H = ROOT / "release" / "part3" / "hashes"
SHOPS = ["bagnodistile", "deghi", "dwelli", "ikea", "inbagno", "iperceramica", "jobagno", "obi"]


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write(name: str, files: list) -> None:
    files = sorted(files)
    with ThreadPoolExecutor(8) as ex:
        digs = list(ex.map(sha, files))
    (H / name).write_text("".join(f"{d}  {f.relative_to(ROOT)}\n" for d, f in zip(digs, files)), encoding="utf-8")
    print(name, len(files), "files", flush=True)


POST_FREEZE_WITHHELD = ["results/scored_v2/evidence_pack/*.md", "results/scored_v2/failure_analysis.md", "results/scored_v2/failure_analysis.csv",
                        "results/scored_v2/failure_classification/failure_classification.csv", "results/scored_v2/failure_classification/failure_classification_frozen.csv",
                        "results/scored_v2/failure_classification/failure_classification_counts.*", "results/scored_v2/failure_classification/spot_check_20_rows.md",
                        "results/scored_v2/failure_classification/confirmations.md", "results/scored_v2/failure_classification/METHOD.md",
                        "results/scored_v2/post_freeze_checks/request_4298/request_4298.md", "results/scored_v2/post_freeze_checks/quote_recount/quote_events.csv",
                        "results/scored_v2/page_repair_checks/strip_review.*", "replay_fix/retrieved_not_opened.md"]


def main():
    H.mkdir(parents=True, exist_ok=True)
    if "--postfreeze-only" in sys.argv:       # withheld files made AFTER the freeze (not in FROZEN.txt): their state on the day of the release
        write("post_freeze_withheld_sha256.txt", [p for g in POST_FREEZE_WITHHELD for p in ROOT.glob(g) if p.is_file()])
        return
    if "--raw-only" in sys.argv:
        write("raw_pages_sha256.txt", [p for s in SHOPS for p in (ROOT / "harness" / "raw" / f"{s}_s2").rglob("*") if p.is_file()])
        return
    rows = ["request_id,sha256_of_request_text_utf8"]
    for l in (ROOT / "intents_scored_v2" / "intents.jsonl").read_text(encoding="utf-8").splitlines():
        if l.strip():
            d = json.loads(l)
            rows.append(f"{d['id']},{hashlib.sha256(d['text'].encode('utf-8')).hexdigest()}")
    (H / "requests.csv").write_text("\n".join(rows) + "\n", encoding="utf-8")
    write("inputs_sha256.txt", [ROOT / p for p in ["intents_scored_v2/intents.jsonl", "intents_scored_v2/decline_filters.json", "intents_scored_v2/applicability.csv",
                                                   "intents_scored_v2/stability_sample.csv", "intents_scored_v2/applicability_sensitivity.csv", "results/judge_cache.jsonl", "harness/prompts/answer_key_thresholds_v1.txt", "harness/prompts/answer_key_thresholds_v1.sha256",
                                                   "results/llm_usage.jsonl"] if (ROOT / p).exists()])
    write("keys_sha256.txt", list((ROOT / "answer_keys_v2").glob("*.json")))
    write("records_sha256.txt", [p for s in SHOPS for p in (ROOT / "harness" / "records" / f"{s}_s2").glob("*.json")])
    write("index_sha256.txt", [p for s in SHOPS for p in (ROOT / "harness" / "index" / f"{s}_s2").rglob("*") if p.is_file()])
    write("traces_sha256.txt", list((ROOT / "harness" / "traces").glob("*.jsonl")))
    if "--raw" in sys.argv:
        write("raw_pages_sha256.txt", [p for s in SHOPS for p in (ROOT / "harness" / "raw" / f"{s}_s2").rglob("*") if p.is_file()])


if __name__ == "__main__":
    main()
