# caria-studies

Data, protocols and analysis scripts behind the studies published on [caria.so](https://caria.so). Each study has its own folder; each part of a study is a self-contained package that can be read, checked and cited on its own.

## Studies

| Study | Part | Paper | Package |
|---|---|---|---|
| Evaluating agentic ecommerce readiness | III. Two agents, eight shops, sixty requests | {{PAPER_URL}} | [`agentic-ecommerce-readiness/part3/`](agentic-ecommerce-readiness/part3/) |

## What a package contains

Every package is should follow the same layout, so a reader who knows one can find their way in the next:

| Folder | Holds |
|---|---|
| `protocol/` | The study protocol as it stood, the freeze records, and any later protocols |
| `setup/` | Prompts, tool definitions, run settings, and the answer keys that are released |
| `results/` | The scored report, the corrections log (`ERRATA.md`), per-run tables and the checks run after the freeze |
| `evidence/` | One card per case quoted in the paper, with the exact lines quoted |
| `figures/` | The data behind each chart and the script that draws it |
| `analysis/` | The scripts that produce the files above |
| `hashes/` | SHA-256 hashes of every file, released or withheld |

Each package's own `README.md` says what is included, what is withheld and why, and maps every section of its paper to the files that back it.

## What is withheld, and how to check it

Some material stays private: the buyer requests (so they can be reused in later runs), the saved retailer catalogues and agent traces (the retailers' content), and in some studies the code that runs the agents. Their SHA-256 hashes are published in each package's `hashes/` folder, so anyone given access later can confirm the files are unchanged. To request access, open an issue or write to {{CONTACT}}.

## Corrections

Errors found after a freeze are recorded in that package's `ERRATA.md`, with the date and the reason. Frozen files are never edited in place.

## Licence

Data and text: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Scripts: MIT. Each package carries its own `LICENSE` and `CITATION.cff`.

## Author

Federico Caria
