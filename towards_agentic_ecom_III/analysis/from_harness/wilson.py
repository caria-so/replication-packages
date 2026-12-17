"""Wilson score interval for a binomial rate, and an appendix generator for a markdown report.

from harness.wilson import wilson, fmt     # fmt(5, 19) -> '5/19 (26%) [12–49%]'
python -m harness.wilson STUDY_2_report.md  # table of every 'k of n' / 'k/n' count in the file with its 95% interval
"""
import math, re, sys

Z = 1.959964  # 95%


def wilson(k: int, n: int, z: float = Z):
    if n <= 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def fmt(k: int, n: int) -> str:
    if n == 0:
        return "0/0"
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({100 * k / n:.0f}%) [{100 * lo:.0f}–{100 * hi:.0f}%]"


COUNT_RE = re.compile(r"(?<![\d.,/x×])(\d+) ?(?:of|/) ?(\d+)(?![\d/x×.,]\d|[\d/x×])")
SKIP_BEFORE = re.compile(r"(char|line|page|row|\bday|\bd)\s*$", re.I)


def appendix(path: str) -> str:
    """Every integer count 'k of n' / 'k/n' (k <= n, n >= 2) in the markdown, with the nearest heading, line number and Wilson 95% interval."""
    out, heading = [], ""
    for ln, line in enumerate(open(path, encoding="utf-8"), 1):
        if line.startswith("#"):
            heading = line.strip("# \n")[:60]
        for m in COUNT_RE.finditer(line):
            k, n = int(m.group(1)), int(m.group(2))
            if k > n or n < 2 or SKIP_BEFORE.search(line[:m.start()]) or (k, n) == (3, 8) or "tests/test_" in line:  # 3/8 is the inch size; test counts are not rates
                continue
            ctx = line[max(0, m.start() - 45):m.end() + 20].replace("|", "/").replace("\n", " ").strip()
            out.append(f"| {ln} | {heading} | …{ctx}… | {fmt(k, n)} |")
    return "| line | section | context | k/n, rate, Wilson 95% |\n|---|---|---|---|\n" + "\n".join(out)


if __name__ == "__main__":
    print(appendix(sys.argv[1]))
