-- 1. Data paakkradhu
SELECT * FROM cookie_cats LIMIT 10;

-- 2. Total rows, unique users
SELECT COUNT(*) AS total_rows, COUNT(DISTINCT userid) AS unique_users
FROM cookie_cats;

-- 3. Users per version
SELECT version, COUNT(*) AS users
FROM cookie_cats
GROUP BY version;

-- 4. Outlier (top 5 players)
SELECT userid, version, sum_gamerounds
FROM cookie_cats
ORDER BY sum_gamerounds DESC
LIMIT 5;

-- 5. Average rounds (outlier illama)
SELECT version, ROUND(AVG(sum_gamerounds), 2) AS avg_rounds
FROM cookie_cats
WHERE sum_gamerounds < 40000
GROUP BY version;

-- 6. Day 1, Day 7 retention %
SELECT version,
  ROUND(AVG(LOWER(retention_1) IN ('true','1')) * 100, 2) AS day1_retention,
  ROUND(AVG(LOWER(retention_7) IN ('true','1')) * 100, 2) AS day7_retention
FROM cookie_cats
GROUP BY version;

-- 7. Player group wise retention
SELECT
  CASE
    WHEN sum_gamerounds = 0 THEN '1. Never played'
    WHEN sum_gamerounds <= 30 THEN '2. 1-30 rounds'
    WHEN sum_gamerounds <= 100 THEN '3. 31-100 rounds'
    ELSE '4. 100+ rounds'
  END AS player_group,
  COUNT(*) AS users,
  ROUND(AVG(LOWER(retention_7) IN ('true','1')) * 100, 2) AS day7_retention
FROM cookie_cats
WHERE sum_gamerounds < 40000
GROUP BY player_group
ORDER BY player_group;