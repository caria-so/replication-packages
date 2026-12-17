> **Release note (17 December 2026).** Copied from the private repository with this note added. Released from the folders named below:
> `search_effort/` (all three files), `quote_recount/` (`quote_recount.md` and `composite_rows.csv`), `request_4298/` (`verdicts.csv` only).
> **Withheld:** `quote_events.csv` (every judge quote with page text) and `request_4298.md` (request text and depth quotes). The scripts
> `check_search_effort.py`, `check_quote_recount.py` and `check_request_4298.py` are in `../../analysis/repo_scripts/`; they need withheld inputs.

# Post-freeze checks (Dec 13, no API calls)

Frozen files are read only. Each folder is produced by one script in `analysis/`.

| folder | script | what |
|---|---|---|
| `search_effort/` | `analysis/check_search_effort.py` | search calls per run and k used, per model, and for the never-retrieved pairs only (`search_effort.md`, `summary.csv`, `per_run.csv`) |
| `quote_recount/` | `analysis/check_quote_recount.py` | judge quotes flagged `quote_ok = n`, recounted after normalising quotes, whitespace and case (`quote_recount.md`, `quote_events.csv`, `composite_rows.csv`) |
| `request_4298/` | `analysis/check_request_4298.py` | every verdict on request 4298 with the depth quotes, for the owner's decision on 80 mm and an 8 cm wall (`request_4298.md`, `verdicts.csv`); the Jo-Bagno 4298 replay write-up is on hold |
