# Part 3 — Visualization, EDA & Business Thinking

Self-contained and offline: profiles the trending data, tells a visual story
with Matplotlib + Plotly (each chart interpreted in the notebook **and**
below), runs structured EDA (distributions/outliers, correlation, funnel,
retention, cohorts), and ends with a content-strategy briefing.

## Install & run
```bash
pip install pandas numpy matplotlib plotly jupyter   # Python 3.9+
jupyter notebook part3_visualization_eda.ipynb
# Kernel → Restart & Run All   (no network access needed)
```
In Colab: open the notebook from the cloned repo and Run All.
Matplotlib charts are also saved as PNG artifacts in `charts/`:
`01_category_record_counts.png`, `02_histogram_log_views.png`,
`03_scatter_views_likes.png`, `04_records_per_day.png`,
`05_boxplot_views_by_category.png`, `06_correlation_heatmap.png`,
`07_retention_curve.png`. Plotly charts are interactive in the notebook
(hover for video titles).

## Contents & data source
| Path | What |
|---|---|
| `part3_visualization_eda.ipynb` | Executed analysis notebook (profile → charts → EDA → briefing). |
| `data/USvideos.csv` (16,150) · `GBvideos.csv` (12,000) · `INvideos.csv` (14,000) · `CAvideos.csv` (8,000) · `categories.csv` | This Part's **own committed copy**: 50,150 raw records, 4 countries. |
| `scripts/make_part3_copy.py` | Provenance: verbatim copy of the repo's Part-2 data copy (documented trimmed samples mirroring the Kaggle "YouTube Trending Video Statistics" schema: `trending_date` in `yy.dd.mm`, `publish_time` ISO-8601). Overwrite `data/*.csv` with real Kaggle files to use the full dataset. |
| `charts/*.png` | Saved Matplotlib chart images. |

## Profile & cleaning (documented in notebook §1)
Raw combined shape **(50,150 × 17)**. Missing % before cleaning — every affected column:
description 1,019 (2.032%), dislikes 404 (0.806%), comment_count 391 (0.780%), likes 384
(0.766%), views 373 (0.744%), publish_time 260 (0.518%), trending_date 257 (0.512%),
ratings_disabled 181 (0.361%); all other columns 0%.
Cleaning: duplicates on (country, video_id, trending_date) removed **203**;
removed/errored-video records dropped **135**; rows with missing/unparseable
dates or identity dropped **511**; category names added by left merge (0 lost,
0 unmatched); `days_to_trend` computed. **Cleaned shape (49,301 × 19)**, trending
2017-01-01 → 2017-12-28, 38,230 unique (country, video) entities.

## Chart interpretations (every chart: 2–4 sentences + why the chart type fits)

**M1 — Bar chart, records per category** (`charts/01_category_record_counts.png`).
Nonprofits & Activism leads with 3,378 records and Science & Technology trails with
3,155, but the spread is only about 7% relative to the smallest category, so no category
dominates trending by volume and supply is broadly balanced across all 15 categories.
A bar chart fits because the x-variable (category) is categorical and the y-variable is a
single count per category — bar length encodes magnitude directly and categories stay
comparable at a glance. (Horizontal bars keep long category names readable.)

**M2 — Histogram of log1p(views)** (`charts/02_histogram_log_views.png`).
On the log scale most records pile into a broad central mass (roughly log1p 9–13, i.e.
tens of thousands to a few hundred thousand views) with a long, thin right tail of
exceptional videos reaching log1p ≈ 18. Logging reveals the shape of the typical video
that raw views (0 to 70 million) would crush into one unreadable spike at the left.
A histogram fits because views are continuous: binning them shows the distribution's
centre, spread and skew, which a bar chart of raw categories could not.

**M3 — Scatter, views vs likes (5,000-record sample, log–log)** (`charts/03_scatter_views_likes.png`).
Likes rise tightly with views along a diagonal band on log–log axes: the most-viewed
videos are almost invariably the most-liked, with only a thin scatter of low-like
outliers below the band. Reporting r ≈ 0.87 quantifies that visual straight line.
A scatter plot fits because both variables are continuous and the question is about their
joint relationship for individual records — aggregated bars would hide the per-video
pattern and the outliers.

**M4 — Line chart, trending records per day** (`charts/04_records_per_day.png`).
Daily trending volume hovers around a mean of roughly 147 records per day (49,301 records
over 336 trending days) with day-to-day wobble rather than a strong trend or seasonal spike
visible at this resolution. Brief peaks and dips are short-lived, suggesting the trending
list is replenished continuously instead of in bursts. A line chart fits because the
x-variable is ordered time: connecting consecutive days shows continuity, level shifts and
spikes that isolated bars would fragment.

**M5 — Box plot, views by category (log10)** (`charts/05_boxplot_views_by_category.png`).
Median views are surprisingly similar across categories (the red median lines cluster
together), while the boxes show every category has a wide spread and a long upper tail of
viral outliers stretching far above the whiskers. In other words, category has little
bearing on the *typical* video's views; breakout hits occur everywhere. A box plot fits
because we are comparing the full distribution (median, spread, outliers) of one continuous
variable across 15 categorical groups — means alone would be dragged by the outliers the
boxes expose.

**P1 — Interactive Plotly scatter, views vs likes by category, title on hover.**
Hovering any point reveals its title, country and channel, and the colour mix along the
diagonal band confirms the views–likes relationship (M3) is not driven by one category —
every colour stretches from niche to viral. The few points falling well below the band are
the interesting exceptions (high views, comparatively few likes). An interactive scatter
fits here because colour adds a third (categorical) variable and hover recovers the identity
of individual videos, which neither a static scatter nor an aggregate chart can show.

**P2 — Interactive Plotly grouped bar, average views per category × country.**
No country wins everywhere: India averages the highest views in several categories
(e.g. Autos & Vehicles ≈ 522,998) while the UK leads others (Film & Animation ≈ 573,337)
and the US leads still others (News & Politics ≈ 543,741), yet the country gaps within a
category are modest relative to the viral outliers seen in M5. A grouped bar chart fits
because we are comparing one numeric summary (mean views) across two categorical dimensions
(category × country), and grouping keeps the country comparison inside each category where
it belongs.

**M6 — Correlation heatmap** (`charts/06_correlation_heatmap.png`).
The two strongest off-diagonal correlations are **views × comment_count (r ≈ 0.88)** and
**views × likes (r ≈ 0.87)**: bigger-audience videos attract proportionally more comments
and likes, consistent with the scatter in M3/P1. By contrast `days_to_trend` is essentially
uncorrelated with every engagement metric (|r| < 0.01), so *how fast* a video trends says
almost nothing about *how much* it engages. A heatmap fits because the object of interest is
a full symmetric matrix of pairwise numeric relationships — colour intensity makes the strong
blocks obvious while the annotated values keep exact magnitudes readable. **Correlation here
does not prove likes cause views (or vice versa):** both are plausibly driven by a third
factor — the platform recommending/promoting already-popular videos to larger audiences —
and likes and views are also recorded over the same exposure window.

**M7 — Retention curve** (`charts/07_retention_curve.png`).
Retention collapses immediately: 100% on day 1, only ≈21.1% reach a second distinct
trending day, ≈6.2% a third, ≈0.3% a fifth and ≈0.01% a seventh, so the typical trending
video vanishes after a single day. The US retains slightly better than India (≈24.3% vs
≈22.6% on day 2) and Music ≈22.0% vs Gaming ≈20.7% — gaps of a couple of points, not a
structural advantage. A line chart fits because retention is an ordered survival sequence
over time: the slope between successive days *is* the story (where the cliff is), which bars
would flatten. What separates stayers: multi-day videos average peak views of ≈988,000 vs
≈486,000 for one-day videos — reach, not category, is the visible separator, and about 79%
of videos are one-day disappearances.

## Distributions & outliers
| Column | Mean | Median | Mode | Q1 | Q3 | IQR | IQR outliers |
|---|---|---|---|---|---|---|---|
| views | 493,164 | 118,313 | 0 | 36,786 | 424,355 | 387,570 | **6,480 (13.2%)** above 1,005,709 |
| likes | 11,588 | 2,474 | 0 | 737 | 9,099 | 8,362 | **6,480 (13.2%)** above 21,642 |

**Skewness:** for both, mean > median > mode, so **both are strongly right-skewed** (mode 0
reflects zero-inflated records). **Decision: keep the outliers** — on right-skewed data the
IQR rule flags the legitimate viral tail that a trending analysis exists to study; removing
them would distort every mean. They are handled via medians/logs instead.

## Funnel (unique videos, 38,230 entities)
| Stage | Videos | % of stage 1 | % of previous stage |
|---|---|---|---|
| 1. Ever trended | 38,230 | 100.0% | — |
| 2. Peak views > median (155,299) | 18,991 | 49.7% | 49.7% |
| 3. Peak views > 90th percentile (1,603,505) | 3,799 | 9.9% | **20.0% ← largest drop-off** |
| 4. …and ≥ 1,000 comments | 3,771 | 9.9% | 99.3% |

The largest drop-off is stage 2 → 3 (an 80% stage-to-stage loss), mostly by construction
(median → top decile excludes 80% of the above-median half); it suggests breakout reach is
scarce even among trending videos, and once cleared, the comment bar barely binds (99.3%
pass) — comment volume follows reach rather than gating it.

## Retention results (distinct trending days; day 1 = first trending day)
Overall: **day 2 = 21.05%, day 3 = 6.18%, day 5 = 0.28%, day 7 = 0.01%** (day 4 = 1.39%).
US: 24.3 / 8.5 / 0.5 / 0.0 · IN: 22.6 / 6.9 / 0.3 / 0.0 · Music: 22.0 / 5.7 / 0.2 / 0.0 ·
Gaming: 20.7 / 5.9 / 0.3 / 0.0 (days 2/3/5/7). About **78.9% of videos never reach a second
distinct trending day**; multi-day videos average peak views ≈988,343 vs ≈485,939 for
one-day videos. Definition (stated in notebook §7): retained on day k iff the video's
distinct-trending-day count ≥ k.

## Cohort conclusion
By first-trending month, January (3,962 videos; avg peak ≈712,276; avg lifespan ≈1.6 days)
declines steadily to December (2,548; ≈495,992; ≈1.0 days), while median days-to-trend is
flat at ≈3 days. The apparent January advantage is plausibly explained by observation time
(right-censoring): early cohorts have up to eleven extra months to reappear within the
fixed window, December cohorts only weeks — so cohort differences here measure window
position more than content quality.

## Content strategy briefing (7 sentences)
Entertainment-adjacent categories do not dominate by volume: the largest category,
Nonprofits & Activism, contributes 3,378 of 49,301 cleaned records (about 7%) and Science &
Technology the fewest at 3,155, so trending supply is broadly balanced across all 15
categories. Speed matters: the median video reaches trending 3 days after publishing and
every retained video does so within 6 days, so content teams should expect the trending
window to open almost immediately or not at all. Longevity is rare because about 79% of
unique videos appear on only one distinct trending day, while the roughly 21% that return
average peak views near 988,000 compared with about 486,000 for one-day videos. That gap
suggests repeat trending is associated with broadly appealing, high-reach content rather
than a category effect, since multi-day shares are similar across categories (roughly 20 to
22 percent). Countries differ modestly: the US contributes the most unique videos (11,595)
and retains about 24% to a second trending day, while India has the highest average peak
views (about 610,229) but retains about 23%. Our recommendation is therefore to optimise for
immediate engagement in the first three days and to reuse formats that earn broad reach,
rather than chasing a single dominant category or country. A key limitation is that this
dataset only contains videos that already trended within a fixed 2017 window, so it cannot
tell us why non-trending videos failed or whether these patterns still hold on today's
platform.
