"""Documented slimming/perturbation step for THIS Part's own data/ copy.

Part 2 is self-contained: it ships its own copy of the country CSVs +
categories.csv in part2_numpy_pandas/data/ (copied from the Part 1 sample
files, which mirror the Kaggle 'YouTube Trending Video Statistics' schema).
To make the data-quality exercises (missing values, duplicates) demonstrable
rather than vacuous, this script deterministically (seed 7):
  * duplicates 150 randomly chosen US rows exactly (appended),
  * blanks `description` on ~2% of rows in every country file,
  * flags ~0.3% of rows video_error_or_removed = true.
All original Part-1-style dirt (blank/bad numerics, bad dates) is retained.
Re-running on the Part 1 files reproduces part2_numpy_pandas/data/ exactly.
"""
import csv
import random
from pathlib import Path

rng = random.Random(7)
HERE = Path(__file__).resolve().parent
PART2_DATA = HERE.parent / "data"
COUNTRIES = ["US", "GB", "IN", "CA"]

# Part 1 may be checked out beside the Part 2 folder or beside its parent.
# Resolve the source from the script location instead of assuming one layout.
PART1_DATA_CANDIDATES = [
    parent / "part1_python_foundations" / "data"
    for parent in HERE.parents
]
PART1_DATA = next(
    (candidate for candidate in PART1_DATA_CANDIDATES
     if all((candidate / f"{country}videos.csv").is_file() for country in COUNTRIES)
     and (candidate / "categories.csv").is_file()),
    None,
)

if PART1_DATA is None:
    print("Part 1 source CSVs were not found. Existing Part 2 data was left unchanged.")
    print("Place part1_python_foundations/data beside the Part 2 project (or one of its parent folders), then rerun.")
    raise SystemExit(0)

for country in COUNTRIES:
    src, dst = PART1_DATA / f"{country}videos.csv", PART2_DATA / f"{country}videos.csv"
    with open(src, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        rows = list(reader)
        fields = reader.fieldnames
    for row in rows:
        if rng.random() < 0.02:
            row["description"] = ""
        if rng.random() < 0.003:
            row["video_error_or_removed"] = "true"
    if country == "US":                      # exact duplicate rows
        rows += [dict(r) for r in rng.sample(rows, 150)]
    with open(dst, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print(country, len(rows))

with open(PART1_DATA / "categories.csv", encoding="utf-8") as fh:
    (PART2_DATA / "categories.csv").write_text(fh.read(), encoding="utf-8")
print("categories.csv copied")
