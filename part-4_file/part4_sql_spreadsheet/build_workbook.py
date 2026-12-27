from pathlib import Path
import pandas as pd
from openpyxl import Workbook
from openpyxl.formatting.rule import FormulaRule
from openpyxl.utils import get_column_letter
from openpyxl.workbook.defined_name import DefinedName

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUT_XLSX = BASE_DIR / "trending_analysis.xlsx"


def main() -> None:
    categories = pd.read_csv(DATA_DIR / "categories.csv")
    videos = pd.read_csv(DATA_DIR / "videos.csv")
    records = pd.read_csv(DATA_DIR / "trending_records.csv")

    # Sort records by views descending for the records sheet
    records_sorted = records.sort_values("views", ascending=False).reset_index(drop=True)

    wb = Workbook()

    # Sheet 1: summary (KPIs, headline formulas, cross-check, pivot placeholder)
    ws_sum = wb.active
    ws_sum.title = "summary"
    ws_sum.append(["Metric", "Value", "Notes"])
    ws_sum.append(["Total Trending Records", "=COUNTA(trending_records!A2:A11)", "Row count"])
    ws_sum.append(["Overall Average Views", "=AVERAGE(TopViewsRange)", "Uses named range"])
    ws_sum.append(["Total Views (All Records)", "=SUM(TopViewsRange)", "Uses named range"])
    ws_sum.append(["Records in IN", '=COUNTIF(trending_records!C2:C11,"IN")', "Cross-check 1"])
    ws_sum.append(["Records in US", '=COUNTIF(trending_records!C2:C11,"US")', ""])
    ws_sum.append(["Records in GB", '=COUNTIF(trending_records!C2:C11,"GB")', ""])
    ws_sum.append([
        "Music Avg Views (from mapped sheet)",
        '=AVERAGEIF(trending_records!J2:J11,"Music",trending_records!E2:E11)',
        "Cross-check 2",
    ])

    # Sheet 2: categories_lookup
    ws_cat = wb.create_sheet("categories_lookup")
    ws_cat.append(list(categories.columns))
    for row in categories.itertuples(index=False):
        ws_cat.append(list(row))

    # Sheet 3: videos_ref
    ws_vid = wb.create_sheet("videos_ref")
    ws_vid.append(list(videos.columns))
    for row in videos.itertuples(index=False):
        ws_vid.append(list(row))

    # Sheet 4: trending_records (includes VLOOKUP/XLOOKUP helper columns)
    headers = list(records_sorted.columns) + ["category_id", "category_name", "top_10_pct_cutoff"]
    ws_rec = wb.create_sheet("trending_records")
    ws_rec.append(headers)

    cat_map = dict(zip(videos["video_id"], videos["category_id"]))
    n_rows = len(records_sorted)

    for idx, row in enumerate(records_sorted.itertuples(index=False), start=2):
        vid_id = row.video_id
        cat_id = cat_map.get(vid_id, "")
        # VLOOKUP works universally in Excel/LibreOffice; XLOOKUP is noted in README
        lookup_formula = f"=VLOOKUP(I{idx},categories_lookup!$A$2:$B$8,2,FALSE)"
        pct_formula = f"=PERCENTILE($E$2:$E${n_rows + 1},0.9)"
        ws_rec.append(list(row) + [cat_id, lookup_formula, pct_formula])

    # AutoFilter on records sheet
    last_col = get_column_letter(len(headers))
    ws_rec.auto_filter.ref = f"A1:{last_col}{n_rows + 1}"

    # Named range for views column
    defn = DefinedName(
        name="TopViewsRange",
        attr_text=f"trending_records!$E$2:$E${n_rows + 1}",
    )
    wb.defined_names.add(defn)

    # Conditional formatting: highlight top 10% of views
    rule = FormulaRule(
        formula=[f"$E2>=PERCENTILE($E$2:$E${n_rows + 1},0.9)"],
        stopIfTrue=False,
    )
    ws_rec.conditional_formatting.add(f"E2:E{n_rows + 1}", rule)

    # Sheet 5: pivot_notes (instructions/reference for Excel/LibreOffice PivotTable refresh)
    ws_piv = wb.create_sheet("pivot_summary")
    ws_piv.append(["Create PivotTable in Excel/LibreOffice from trending_records!A1:J11"])
    ws_piv.append(["Rows", "category_name"])
    ws_piv.append(["Columns", "country"])
    ws_piv.append(["Values", "Average of views"])

    wb.save(OUT_XLSX)
    print("Wrote", OUT_XLSX)


if __name__ == "__main__":
    main()