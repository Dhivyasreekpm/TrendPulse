from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "raw_data"
OUT_DIR = BASE_DIR / "data"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def main() -> None:
    categories = pd.read_csv(RAW_DIR / "categories_raw.csv")
    videos_raw = pd.read_csv(RAW_DIR / "videos_raw.csv")
    records_raw = pd.read_csv(RAW_DIR / "trending_raw.csv")

    # 1. Categories (one row per category_id)
    categories_clean = (
        categories[["category_id", "category_name"]]
        .dropna(subset=["category_id", "category_name"])
        .drop_duplicates(subset=["category_id"])
        .sort_values("category_id")
    )
    categories_clean["category_id"] = categories_clean["category_id"].astype(int)

    # 2. Videos (one row per unique video_id)
    videos_clean = (
        videos_raw[["video_id", "title", "channel_title", "category_id", "publish_time"]]
        .dropna(subset=["video_id", "category_id"])
        .drop_duplicates(subset=["video_id"])
    )
    videos_clean["category_id"] = videos_clean["category_id"].astype(int)

    # Validate foreign keys against categories
    videos_clean = videos_clean.merge(
        categories_clean[["category_id"]], on="category_id", how="inner"
    )

    # 3. Trending records (one row per video_id + country + trending_date)
    records_clean = (
        records_raw[
            [
                "video_id",
                "country",
                "trending_date",
                "views",
                "likes",
                "dislikes",
                "comment_count",
            ]
        ]
        .dropna(subset=["video_id", "country", "trending_date"])
        .drop_duplicates(subset=["video_id", "country", "trending_date"])
        .merge(videos_clean[["video_id"]], on="video_id", how="inner")
        .reset_index(drop=True)
    )
    records_clean.insert(0, "record_id", records_clean.index + 1)

    for col in ["views", "likes", "dislikes", "comment_count"]:
        records_clean[col] = pd.to_numeric(records_clean[col], errors="coerce").fillna(0).astype(int)

    categories_clean.to_csv(OUT_DIR / "categories.csv", index=False)
    videos_clean.to_csv(OUT_DIR / "videos.csv", index=False)
    records_clean.to_csv(OUT_DIR / "trending_records.csv", index=False)

    print("Exported:", len(categories_clean), len(videos_clean), len(records_clean))


if __name__ == "__main__":
    main()