"""Part 3 data provenance: this folder ships its OWN copy of the data.

Copies the country CSVs + categories.csv verbatim from the repository's
Part 2 copy (part2_numpy_pandas/data/, itself a documented trimmed sample
mirroring the Kaggle 'YouTube Trending Video Statistics' schema — see
part2 README / scripts). Part 3 then applies its own cleaning in-notebook
(parse types, drop duplicates, drop removed/errored videos, add category
names), so it can be graded from this folder alone, offline.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parents[1] / "part2_numpy_pandas" / "data"
DST = HERE.parent / "data"
DST.mkdir(parents=True, exist_ok=True)
for name in ["USvideos.csv", "GBvideos.csv", "INvideos.csv", "CAvideos.csv", "categories.csv"]:
    (DST / name).write_bytes((SRC / name).read_bytes())
    print(name, "copied")
