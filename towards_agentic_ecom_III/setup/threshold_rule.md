# The generic threshold rule for answer keys

Text of the module `harness/forum_thresholds.py` (code withheld, on request). A model only extracts each numeric requirement and copies the poster's qualifier words (prompt `answer_key_thresholds_v1.txt`, withheld: its examples quote requests; sha256 in `hashes/`); this rule then fixes the tolerance, identically for every key.

```
The ONE generic threshold rule for draft answer keys (owner instruction 2026-12-01). Pure code, no model, applied identically to every key.

A model (prompt answer_key_thresholds_v1.txt) only extracts each numeric requirement as a structured quantity and copies the poster's own
qualifier words; it never chooses a tolerance. This module then decides, in this order, for each quantity:

  1. the poster wrote a tolerance of their own ("+/-10 cm")      -> kept as written                       rule_applied "poster's own tolerance kept"
  2. direction max/min (max, massimo, sotto, under, non superiore,
     a price called too high above N ...)                         -> hard limit at the stated number        "hard limit max|min (no tolerance)"
  3. approximate word (circa, sui, diciamo, ca., about, ...)      -> +-10 %                                 "approx +-10%"
     (an approximate PRICE is a ceiling at +10 %, no floor; owner refinement 2026-12-02)       "approx price: ceiling +10%, no floor"
  4. a stated range (70-80, tra 400 e 700)                        -> the range as stated                    "range as stated (no tolerance)"
  5. exact dimension (cm, mm, m)                                  -> +-1 cm                                 "exact dimension +-1 cm"
  6. exact price (euro)                                           -> exact, no tolerance                    "exact price (no tolerance)"
  7. any other number (count, angle, thread)                      -> exact                                  "exact value (no tolerance)"

Where two cues meet (a limit word plus an approximate word) the limit wins and the label says so, so the owner can look at the row.
```

Word lists and constants the rule uses:

```python
APPROX_RE = re.compile(r"\b(circa|ca|sui|sugli|sulle|sullo|diciamo|all'incirca|incirca|approssimativamente|intorno a|più o meno|about|around|approx\w*)\b|~", re.I)
LIMIT_RE = re.compile(r"\b(max|massim\w*|min|minim\w*|sotto|under|inferior\w*|superior\w*|non oltre|oltre|entro|fino a|meno di|più di|almeno|sopra|over|below|above)\b", re.I)
UNIT_ALIASES = {"metri": "m", "metro": "m", "centimetri": "cm", "centimetro": "cm", "millimetri": "mm", "millimetro": "mm", "€": "euro", "eur": "euro"}
DIM_UNITS = {"cm": 1.0, "mm": 10.0, "m": 0.01}          # +-1 cm expressed in the unit
PRICE_UNITS = {"euro", "€", "eur"}
APPROX_PCT = 0.10
```
