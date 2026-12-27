DROP DATABASE IF EXISTS yt_trending_part4;
CREATE DATABASE yt_trending_part4
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE yt_trending_part4;

CREATE TABLE categories (
    category_id INT PRIMARY KEY,
    category_name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE videos (
    video_id VARCHAR(32) PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    channel_title VARCHAR(150) NOT NULL,
    category_id INT NOT NULL,
    publish_time DATETIME NOT NULL,
    CONSTRAINT fk_videos_category
        FOREIGN KEY (category_id) REFERENCES categories(category_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE trending_records (
    record_id INT PRIMARY KEY,
    video_id VARCHAR(32) NOT NULL,
    country CHAR(2) NOT NULL,
    trending_date DATE NOT NULL,
    views BIGINT NOT NULL DEFAULT 0,
    likes BIGINT NOT NULL DEFAULT 0,
    dislikes BIGINT NOT NULL DEFAULT 0,
    comment_count BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT fk_records_video
        FOREIGN KEY (video_id) REFERENCES videos(video_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    CONSTRAINT uq_video_country_date UNIQUE (video_id, country, trending_date)
);

-- Option A: Workbench / CLI file load (adjust path or use Workbench Table Data Import Wizard)
-- LOAD DATA LOCAL INFILE 'data/categories.csv'
-- INTO TABLE categories
-- FIELDS TERMINATED BY ',' ENCLOSED BY '"' LINES TERMINATED BY '\n' IGNORE 1 ROWS;

-- Option B: Deterministic seed inserts matching data/*.csv
INSERT INTO categories (category_id, category_name) VALUES
(1, 'Film & Animation'),
(2, 'Autos & Vehicles'),
(10, 'Music'),
(22, 'People & Blogs'),
(24, 'Entertainment'),
(25, 'News & Politics'),
(28, 'Science & Technology');

INSERT INTO videos (video_id, title, channel_title, category_id, publish_time) VALUES
('vid_001', 'Neon Horizon Official Video', 'PulseRecords', 10, '2026-11-01 10:00:00'),
('vid_002', 'EV Battery Teardown 2026', 'VoltLab', 28, '2026-11-03 14:30:00'),
('vid_003', 'Late Night Monologue Highlights', 'StudioDesk', 24, '2026-11-05 04:00:00'),
('vid_004', 'Monsoon Train Journey Vlog', 'RohanTravels', 22, '2026-11-06 12:00:00'),
('vid_005', 'Budget Policy Explainer', 'CivicBrief', 25, '2026-11-08 08:15:00'),
('vid_006', 'Short Film: Last Train', 'IndieFrame', 1, '2026-11-09 16:00:00');

INSERT INTO trending_records (record_id, video_id, country, trending_date, views, likes, dislikes, comment_count) VALUES
(1, 'vid_001', 'IN', '2026-11-02', 4200000, 310000, 4200, 18500),
(2, 'vid_001', 'US', '2026-11-02', 5100000, 390000, 5100, 22400),
(3, 'vid_002', 'IN', '2026-11-04', 1450000, 98000, 1100, 6400),
(4, 'vid_002', 'GB', '2026-11-05', 920000, 61000, 700, 3900),
(5, 'vid_003', 'US', '2026-11-06', 2800000, 145000, 8900, 11200),
(6, 'vid_003', 'IN', '2026-11-06', 1100000, 54000, 3200, 4100),
(7, 'vid_004', 'IN', '2026-11-07', 1850000, 132000, 950, 7800),
(8, 'vid_005', 'GB', '2026-11-09', 640000, 29000, 4300, 5600),
(9, 'vid_006', 'IN', '2026-11-10', 530000, 41000, 310, 1900),
(10, 'vid_001', 'IN', '2026-11-03', 4950000, 365000, 4800, 20100);

-- Row counts check
SELECT 'categories' AS table_name, COUNT(*) AS row_count FROM categories
UNION ALL
SELECT 'videos', COUNT(*) FROM videos
UNION ALL
SELECT 'trending_records', COUNT(*) FROM trending_records;

-- Q1: Top trending records in IN (WHERE, ORDER BY, LIMIT, aliases)
SELECT
    record_id AS id,
    video_id,
    trending_date AS trend_day,
    views AS view_count
FROM trending_records
WHERE country = 'IN'
ORDER BY views DESC
LIMIT 5;

-- Q2: Distinct countries present (DISTINCT, alias)
SELECT DISTINCT country AS market_code
FROM trending_records
ORDER BY market_code;

-- Q3: Distinct category names in lookup (DISTINCT, alias)
SELECT DISTINCT category_name AS genre
FROM categories
ORDER BY genre;

-- Q4: Average views by country with HAVING threshold
SELECT
    country AS market,
    COUNT(*) AS record_cnt,
    ROUND(AVG(views), 2) AS avg_views
FROM trending_records
GROUP BY country
HAVING AVG(views) >= 1000000
ORDER BY avg_views DESC;

-- Q5: Channels with at least 1 trending record and total views >= 2M (GROUP BY, HAVING)
SELECT
    v.channel_title AS channel_name,
    COUNT(DISTINCT v.video_id) AS distinct_videos,
    SUM(r.views) AS total_views
FROM videos v
JOIN trending_records r ON v.video_id = r.video_id
GROUP BY v.channel_title
HAVING SUM(r.views) >= 2000000
ORDER BY total_views DESC;

-- Q6: Three-table INNER JOIN with video title and category name
SELECT
    r.record_id,
    r.country,
    r.trending_date,
    v.title AS video_title,
    c.category_name,
    r.views
FROM trending_records r
INNER JOIN videos v ON r.video_id = v.video_id
INNER JOIN categories c ON v.category_id = c.category_id
ORDER BY r.views DESC;

-- Q7: LEFT JOIN from categories to videos (finds categories with no videos)
SELECT
    c.category_id,
    c.category_name,
    COUNT(v.video_id) AS video_count
FROM categories c
LEFT JOIN videos v ON c.category_id = v.category_id
GROUP BY c.category_id, c.category_name
ORDER BY video_count ASC, c.category_id ASC;

-- Q8: RIGHT JOIN from videos to categories (preserves all videos even if category filter/mapping is checked)
SELECT
    v.video_id,
    v.title,
    c.category_id,
    c.category_name
FROM categories c
RIGHT JOIN videos v ON c.category_id = v.category_id
ORDER BY v.video_id;

-- Q9: Cross-check query — IN record count & Music average views
SELECT
    (SELECT COUNT(*) FROM trending_records WHERE country = 'IN') AS in_record_count,
    ROUND((
        SELECT AVG(r.views)
        FROM trending_records r
        JOIN videos v ON r.video_id = v.video_id
        JOIN categories c ON v.category_id = c.category_id
        WHERE c.category_name = 'Music'
    ), 2) AS music_avg_views;