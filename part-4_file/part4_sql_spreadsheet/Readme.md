Markdown
# Part 4 — SQL & Spreadsheet Analysis

## Tools Used
- Python 3 / Pandas (`drop_duplicates()`, `merge()`, `to_csv(..., index=False)`)
- MySQL 8.x / MySQL Workbench
- `openpyxl` (workbook scaffolding) + Excel/LibreOffice Calc (PivotTable refresh & verification)

## Run Order
1. Install the Python dependencies with `python -m pip install -r requirements.txt`.
2. Run `python prepare_data.py` if starting from raw exports (the cleaned CSVs in `data/` are already committed).
3. Open `youtube_trending_analysis.sql` in MySQL Workbench and execute the script top-to-bottom to recreate `yt_trending_part4`, load rows, check counts, and run queries.
4. Run `python build_workbook.py` to generate `trending_analysis.xlsx`, then open it once in Excel/LibreOffice to refresh cached formula/PivotTable values.

## Data Preparation (`data/`)
- `categories.csv`: deduplicated on `category_id` (7 rows).
- `videos.csv`: deduplicated on `video_id`, inner-joined to `categories.csv` to enforce referential integrity (6 rows).
- `trending_records.csv`: deduplicated on `(video_id, country, trending_date)`, inner-joined to `videos.csv`, assigned surrogate `record_id` (10 rows).

## Schema Design Decisions
- **3NF star/snowflake-lite split**: `categories` holds lookup names, `videos` holds video-level metadata once, and `trending_records` stores daily per-country metrics.
- **Constraints**: `FOREIGN KEY` constraints (`ON UPDATE CASCADE`) prevent orphaned records; `UNIQUE (video_id, country, trending_date)` prevents duplicate daily snapshots.

## Row Counts
- `categories`: 7
- `videos`: 6
- `trending_records`: 10

## SQL Queries & Outputs (9 queries)

### Q1 — Top IN trending records (`SELECT`, `WHERE`, `ORDER BY`, `LIMIT`, aliases)
```sql
SELECT record_id AS id, video_id, trending_date AS trend_day, views AS view_count
FROM trending_records WHERE country = 'IN' ORDER BY views DESC LIMIT 5;