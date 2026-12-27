"""Generate a documented SAMPLE dataset matching the Kaggle YouTube Trending schema.

The real source files (USvideos.csv, GBvideos.csv, INvideos.csv, CAvideos.csv,
categories.csv) require a Kaggle download. This script creates trimmed sample
files with the SAME filenames/columns so the notebook runs offline end-to-end
and can be re-run unchanged on the real files. Deterministic (fixed seed).
~0.8% of numeric/date fields are deliberately blank/bad so the notebook's
try/except cleaning and parse-failure reporting have real failures to count.

trending_date uses the dataset's compact yy.dd.mm format (e.g. 17.14.11
= 14 Nov 2017). publish_time is ISO-8601 UTC.
"""
import csv, random
from pathlib import Path

rng = random.Random(42)
OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(parents=True, exist_ok=True)

CATEGORIES = [
    (1, "Film & Animation"), (2, "Autos & Vehicles"), (10, "Music"),
    (15, "Pets & Animals"), (17, "Sports"), (19, "Travel & Events"),
    (20, "Gaming"), (22, "People & Blogs"), (23, "Comedy"),
    (24, "Entertainment"), (25, "News & Politics"), (26, "Howto & Style"),
    (27, "Education"), (28, "Science & Technology"), (29, "Nonprofits & Activism"),
]
CHANNELS = [f"Channel {i:03d}" for i in range(1, 301)] + [
    "Global Music TV", "World Sports Desk", "Tech Daily", "Cooking With Ana"]
TITLE_BITS = ["AMAZING", "incredible", "surprising", "funny", "best", "top 10",
              "you wont believe", "EPIC", "how to", "live", "official", "new",
              "viral", "try not to laugh", "unbelievable", "secret"]
TOPICS = ["goals", "recipes", "gadgets", "dances", "trailers", "pranks",
          "tutorials", "highlights", "songs", "challenges", "reviews"]

def video_id(n): return f"vid{n:07d}"

# Shared pool so some videos genuinely trend in >1 country (set operations).
shared_pool = list(range(1, 9001))
counter = 9001

def make_title():
    t = f"{rng.choice(TITLE_BITS).title()} {rng.choice(TOPICS)} {rng.choice(['ever!','today?','now','2024','gone wrong','at 3am'])}"
    if rng.random() < 0.18: t = t.upper()
    return t

def make_row(vid, country_tz_day):
    global counter
    views = int(rng.lognormvariate(11.5, 1.6))          # median ~100k
    r = rng.random()
    if r < 0.10: views = int(rng.lognormvariate(14.2, 0.7))   # viral tail
    if r < 0.01: views = 0
    divisive = rng.random() < 0.12
    like_ratio = rng.uniform(0.25, 0.55) if divisive else rng.uniform(0.70, 0.99)
    ratings_total = int(views * rng.uniform(0.01, 0.05))
    if divisive: ratings_total = max(ratings_total, 1500)
    likes = int(ratings_total * like_ratio); dislikes = ratings_total - likes
    if rng.random() < 0.012: likes = dislikes = 0
    comments = int(views * rng.uniform(0.0005, 0.01))
    day, month = country_tz_day
    pub_y, pub_m, pub_d = (2017, month, max(1, day - rng.randint(0, 6)))
    row = {
        "video_id": video_id(vid), "trending_date": f"17.{day:02d}.{month:02d}",
        "title": make_title(), "channel_title": rng.choice(CHANNELS),
        "category_id": rng.choice(CATEGORIES)[0],
        "publish_time": f"{pub_y}-{pub_m:02d}-{pub_d:02d}T{rng.randint(0,23):02d}:{rng.randint(0,59):02d}:00.000Z",
        "tags": rng.choice(TOPICS), "views": views, "likes": likes,
        "dislikes": dislikes, "comment_count": comments,
        "thumbnail_link": "https://example.com/thumb.jpg",
        "comments_disabled": str(rng.random() < 0.05).lower(),
        "ratings_disabled": str(rng.random() < 0.03).lower(),
        "video_error_or_removed": "false",
        "description": "Sample row generated to mirror the Kaggle schema.",
    }
    # Deliberately dirty ~0.8% of fields (cleaning must count, not crash).
    for field in ("views", "likes", "dislikes", "comment_count"):
        if rng.random() < 0.008: row[field] = rng.choice(["", "N/A", "bad"])
    if rng.random() < 0.005: row["trending_date"] = rng.choice(["", "invalid"])
    if rng.random() < 0.005: row["publish_time"] = rng.choice(["", "not-a-date"])
    if rng.random() < 0.004: row["ratings_disabled"] = rng.choice(["", "unknown"])
    return row

PLAN = {"US": 16000, "GB": 12000, "IN": 14000, "CA": 8000}   # 50,000 rows
FIELDS = ["video_id","trending_date","title","channel_title","category_id",
          "publish_time","tags","views","likes","dislikes","comment_count",
          "thumbnail_link","comments_disabled","ratings_disabled",
          "video_error_or_removed","description"]

for country, n in PLAN.items():
    with open(OUT / f"{country}videos.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS); w.writeheader()
        for _ in range(n):
            if rng.random() < 0.65:
                vid = rng.choice(shared_pool)
            else:
                vid = counter; counter += 1
            w.writerow(make_row(vid, (rng.randint(1, 28), rng.randint(1, 12))))
    print(country, n)

with open(OUT / "categories.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh); w.writerow(["category_id", "category_json"])
    import json
    for cid, name in CATEGORIES:
        w.writerow([cid, json.dumps({"id": str(cid), "title": name})])
print("categories.csv", len(CATEGORIES))
