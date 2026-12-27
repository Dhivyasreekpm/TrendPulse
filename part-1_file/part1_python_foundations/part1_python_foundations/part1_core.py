"""Reusable core-Python helpers for Part 1 (mirrors the notebook cells).

Only pd.read_csv / df.to_dict('records') come from pandas; everything else
here is core Python (loops, functions, try/except, datetime).
"""
from datetime import datetime

# --- Configuration / thresholds (single source of truth) -------------------
VIRAL_VIEWS = 1_000_000        # >= : Viral Hit candidate
STEADY_VIEWS = 100_000         # >= : Steady Performer candidate
HIGH_LIKE_RATIO = 0.85         # likes / (likes+dislikes) for Viral Hit
STEADY_LIKE_RATIO = 0.70       # minimum for Steady Performer
DIVISIVE_LIKE_RATIO = 0.60     # below this (with enough ratings) -> Divisive
DIVISIVE_MIN_RATINGS = 1_000   # ratings needed before Divisive can trigger
VIRAL_MIN_COMMENTS = 1_000     # comments needed for Viral Hit if ratings off

NUMERIC_FIELDS = ("views", "likes", "dislikes", "comment_count")
BOOLEAN_FIELDS = ("comments_disabled", "ratings_disabled", "video_error_or_removed")
REQUIRED_COLUMNS = ["video_id", "trending_date", "title", "channel_title",
                    "category_id", "publish_time", "views", "likes",
                    "dislikes", "comment_count", "comments_disabled",
                    "ratings_disabled"]


def safe_to_int(value, field, failures):
    """Convert one value to int; on blank/bad input count it and return 0.

    Rule (justified in README/notebook): substitute 0 for a bad COUNT so one
    bad cell never drops a whole trending appearance; the record is still
    classified (zero-view / zero-rating edge cases handle it explicitly).
    Only a missing video_id drops a record (identity cannot be invented).
    """
    try:
        if value is None or (isinstance(value, float) and value != value):  # NaN
            raise ValueError("missing")
        if isinstance(value, str) and value.strip() == "":
            raise ValueError("blank")
        return int(float(value)) if isinstance(value, str) and "." in value.strip() else int(value)
    except (ValueError, TypeError):
        failures[field] = failures.get(field, 0) + 1
        return 0


def safe_to_bool(value, field, failures):
    """Convert true/false/1/0/'True'... to bool; unknown -> False (counted)."""
    if isinstance(value, bool):
        return value
    try:
        text = str(value).strip().lower()
        if text in ("true", "1", "yes"):
            return True
        if text in ("false", "0", "no"):
            return False
        raise ValueError(f"unrecognised boolean: {value!r}")
    except (ValueError, TypeError):
        failures[field] = failures.get(field, 0) + 1
        return False


def parse_trending_date(value, failures, field="trending_date"):
    """Dataset format is yy.dd.mm (e.g. 17.14.11 = 14 Nov 2017) -> date|None."""
    try:
        return datetime.strptime(str(value).strip(), "%y.%d.%m").date()
    except (ValueError, TypeError):
        failures[field] = failures.get(field, 0) + 1
        return None


def parse_publish_time(value, failures, field="publish_time"):
    """ISO-8601 '2017-11-13T17:13:01.000Z' -> datetime|None (never crashes)."""
    text = str(value).strip()
    for fmt in ("%Y-%m-%dT%H:%M:%S.%fZ", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d %H:%M:%S"):
        try:
            return datetime.strptime(text, fmt)
        except (ValueError, TypeError):
            continue
    failures[field] = failures.get(field, 0) + 1
    return None


def clean_record(record, failures):
    """Clean one raw dict in place; return False only if video_id is missing."""
    vid = record.get("video_id")
    if vid is None or str(vid).strip() == "" or str(vid).lower() == "nan":
        failures["video_id"] = failures.get("video_id", 0) + 1
        return False
    record["video_id"] = str(vid).strip()
    for field in NUMERIC_FIELDS:                      # <-- the refactored block
        record[field] = safe_to_int(record.get(field), field, failures)
    for field in BOOLEAN_FIELDS:
        record[field] = safe_to_bool(record.get(field), field, failures)
    record["category_id"] = safe_to_int(record.get("category_id"), "category_id", failures)
    record["trending_date"] = parse_trending_date(record.get("trending_date"), failures)
    record["publish_time"] = parse_publish_time(record.get("publish_time"), failures)
    return True


def clean_records(records, failures=None):
    """Loop with try/except per record so one bad record cannot crash the run."""
    failures = failures if failures is not None else {}
    cleaned = []
    for record in records:
        try:
            if clean_record(record, failures):
                cleaned.append(record)
        except Exception:                              # last-resort guard
            failures["__record__"] = failures.get("__record__", 0) + 1
    return cleaned


def classify_video(record):
    """Rule-based label: Viral Hit / Steady Performer / Divisive /
    Low Engagement / Unrated. See README for thresholds & edge cases."""
    views = record.get("views") or 0
    likes = record.get("likes") or 0
    dislikes = record.get("dislikes") or 0
    comments = record.get("comment_count") or 0

    if views == 0:                                     # edge: zero views
        return "Unrated"
    if record.get("ratings_disabled"):                 # edge: no like ratio exists
        if views >= VIRAL_VIEWS and comments >= VIRAL_MIN_COMMENTS:
            return "Viral Hit"
        if views >= STEADY_VIEWS:
            return "Steady Performer"
        return "Low Engagement"

    total_ratings = likes + dislikes
    if total_ratings == 0:                             # edge: avoid ZeroDivision
        if views >= VIRAL_VIEWS:
            return "Viral Hit"
        if views >= STEADY_VIEWS and comments > 0:
            return "Steady Performer"
        return "Unrated"

    like_ratio = likes / total_ratings                 # safe: total_ratings > 0
    if like_ratio < DIVISIVE_LIKE_RATIO and total_ratings >= DIVISIVE_MIN_RATINGS:
        return "Divisive"                              # nested condition
    if views >= VIRAL_VIEWS and like_ratio >= HIGH_LIKE_RATIO:
        return "Viral Hit"
    if views >= VIRAL_VIEWS:                           # huge reach, mixed opinion
        return "Viral Hit"
    if views >= STEADY_VIEWS and like_ratio >= STEADY_LIKE_RATIO:
        return "Steady Performer"
    return "Low Engagement"


def title_features(title):
    """Iterate characters (for) + words (range/index) of a title.

    Returns dict: uppercase_words, exclamation_marks, question_marks,
    word_count (title length in words), char_count."""
    if not title:
        return {"uppercase_words": 0, "exclamation_marks": 0,
                "question_marks": 0, "word_count": 0, "char_count": 0}
    exclamations = questions = 0
    for ch in title:                                   # character loop
        if ch == "!":
            exclamations += 1
        elif ch == "?":
            questions += 1
    words = str(title).split()
    uppercase_words = 0
    for i in range(len(words)):                        # range() + index access
        word = words[i].strip("!?.")
        if len(word) > 1 and word.isupper():
            uppercase_words += 1
    return {"uppercase_words": uppercase_words, "exclamation_marks": exclamations,
            "question_marks": questions, "word_count": len(words),
            "char_count": len(title)}
