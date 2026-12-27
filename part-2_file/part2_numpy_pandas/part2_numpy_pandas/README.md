# Part 2 — NumPy & Pandas Data Wrangling

Self-contained and offline: computes a transparent engagement score with
NumPy (no explicit Python loops in the score/reshape/broadcast cells), then
loads, inspects, cleans and analyses the trending data with Pandas
(grouping, aggregation, merging, concatenation) — including days-to-trend
and per-video trending lifespan.

## Contents
| Path | What |
|---|---|
| `part2_numpy_pandas.ipynb` | Executed notebook (Restart & Run All reproduces every output; no network use). |
| `engagement.py` | Loop-free NumPy helpers (`safe_ratio`, `minmax_normalize`, `engagement_score`) mirroring the notebook cells — the helper carried over/adapted for this Part. |
| `data/USvideos.csv` (16,150) · `GBvideos.csv` (12,000) · `INvideos.csv` (14,000) · `CAvideos.csv` (8,000) · `categories.csv` | This Part's **own committed copy** of the data: 50,150 records, 4 countries. |
| `scripts/make_part2_copy.py` | How the Part-2 copy was made from the Part-1 sample files (deterministic seed 7: 150 exact duplicate US rows appended, ~2% of descriptions blanked, ~0.3% flagged `video_error_or_removed`, so the cleaning exercises are demonstrable). |

## Install & run
```bash
pip install pandas numpy jupyter     # Python 3.9+, stdlib otherwise
jupyter notebook part2_numpy_pandas.ipynb
# Kernel → Restart & Run All
```
In Colab: open the notebook from the cloned repo and Run All.
**No network access is needed** — all inputs are in `data/`.

## Data source
Same schema as the Kaggle **"YouTube Trending Video Statistics"** files
(per-country `XXvideos.csv` + `categories.csv`; `trending_date` in compact
`yy.dd.mm` format, `publish_time` ISO-8601). The bundled files are documented
trimmed samples generated for Part 1, copied into this folder per the
self-contained rule (see `scripts/make_part2_copy.py`); overwrite `data/*.csv`
with the real Kaggle downloads (same filenames) to run on the full dataset.

## Engagement score — weights and reasoning
```
score = 0.40 · norm_views + 0.35 · norm_likes + 0.25 · norm_comment_count
```
`norm_*` = min-max normalized to [0, 1]. Weights sum to 1.0.
- **Views 0.40** — reach is the primary trending signal, so it dominates.
- **Likes 0.35** — the strongest *active approval* signal per view; outweighs comments.
- **Comments 0.25** — lowest, because comment volume is noisier (praise, criticism and spam count identically).
Diagnostics computed alongside: `like_ratio = likes/(likes+dislikes)` and
`comment_rate = comments/views` via `np.divide(where=denominator != 0)` (0 on
zero denominators — 1,007 zero-rating and 854 zero-view records handled), and
`log_views = np.log1p(views)` because raw views span 0 → 70,000,000+ and
crush every ordinary video into an unreadable spike on a linear axis.
Top-10% flag: `score >= np.quantile(score, 0.90)` → 5,015 records.
Verified: no NaN/inf in the score.

## Data-quality issues found & handling
| Issue | Count (actual) | Handling |
|---|---|---|
| Blank/bad numeric strings (`""`, `"N/A"`, `"bad"`) in views/likes/dislikes/comment_count | views 373 (0.74%), likes 384 (0.77%), dislikes 404 (0.81%), comment_count 391 (0.78%) | `to_numeric(errors="coerce")` → `fillna(0)`; a missing count must not delete a trending appearance. |
| Missing `description` | 1,019 (2.03%) | `fillna("")` — absent text doesn't invalidate engagement metrics. |
| Unparseable dates → `NaT` | trending_date 257 (0.51%), publish_time 260 (0.52%) | `dropna` on both date columns for temporal analysis: **511 rows dropped** (dates cannot be honestly imputed). |
| Flag values outside true/false (`"unknown"`, blank) in `ratings_disabled` | 181 (0.36%) | Mapped to NaN → `fillna(False)` (assume the normal case). |
| `video_error_or_removed == true` | 137 rows | Kept and counted/flagged; filterable in one mask — silently deleting would hide a property of the source. |
| `ratings_disabled` / `comments_disabled` true | 1,481 / 2,514 rows | Kept; ratios guard against zero denominators instead of assuming ratings exist. |
| Zero views / zero likes+dislikes | 481 / 986 rows | Kept; safe-divide ratios return 0.0. |
| Duplicate rows | **203 removed** | Definition: same (`country`, `video_id`, `trending_date`) = one trending appearance. `drop_duplicates(subset=[...], keep="first")`. Same video on a different day is lifespan (§9), not a duplicate. |
| Negative `days_to_trend` (publish after trending) | 0 rows (min 0, median 3, max 6) | Quantified and reported in §9 rather than deleted. |
| `category_id` absent from `categories.csv` | 0 rows | Left merge keeps the record regardless; would be labelled `Unknown category`. |

Missing identity fields (`video_id`/`title`/`channel_title`): none found;
`dropna(subset=[...])` is applied and reports 0 dropped. Columns with no
missing values after type conversion include `video_id`, `title`,
`channel_title`, `tags`, `thumbnail_link`, and the derived score columns.
**Result after cleaning: 49,436 rows**, 0 records lost in the category merge.

## Key methods (acceptance map)
- **NumPy:** shape/dtype printed for every array; `np.sort(views)[::-1][:10]`,
  `views[::100]`, sub-arrays, `np.column_stack` matrix; ratios/normalization/
  score/broadcast all loop-free; (336 × 4) days×countries matrix with
  `flatten()`/`reshape()` round-trip, row-share and column-relative broadcasting.
- **Pandas inspection:** `head()`, `info()`, `describe()`, `shape` per country
  and combined; date/numeric/bool type fixes.
- **Filtering:** `&`/`|` boolean indexing, `loc`, `iloc`, `sort_values` —
  (a) ≥1M views & >50k likes: 2,622 records; (b) top 20 by engagement score;
  (c) Music|Gaming above median views.
- **Joining:** left `merge` on `category_id` (`validate="many_to_one"`),
  49,436 → 49,436 rows, 0 lost, 0 unmatched.
- **Aggregation:** `groupby(...).agg(...)` by category and by country
  (count, mean views/likes/engagement); `value_counts` + percentages;
  publishing weekday (Wed highest avg views) and hour (12:00 highest).
- **Time:** `days_to_trend` described (median 3 days, 100% within 7);
  lifespan via `groupby(...).nunique("trending_date")` — longest 7 distinct
  days; average lifespan per category reported.
- **Combining:** `pd.concat` of per-country frames; per-video ⨝ per-channel
  `merge` (many-to-one, no row explosion: 38,310 rows) → per-channel trending
  video counts and total views.
