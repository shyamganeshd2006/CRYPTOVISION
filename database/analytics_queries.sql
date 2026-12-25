-- 1. Top performers, last 30 days (CTE + window functions + JOIN)
WITH ranked AS (
    SELECT coin_id, price_usd,
           FIRST_VALUE(price_usd) OVER (PARTITION BY coin_id ORDER BY price_date) AS start_price,
           ROW_NUMBER() OVER (PARTITION BY coin_id ORDER BY price_date DESC) AS rn
    FROM historical_prices
    WHERE price_date >= CURRENT_DATE - 30
)
SELECT c.name, ROUND((r.price_usd / r.start_price - 1) * 100, 2) AS return_30d_pct
FROM ranked r
JOIN cryptocurrencies c USING (coin_id)
WHERE r.rn = 1
ORDER BY return_30d_pct DESC;

-- 2. Average daily price change (LAG + GROUP BY)
WITH daily AS (
    SELECT coin_id,
           (price_usd / LAG(price_usd) OVER (PARTITION BY coin_id ORDER BY price_date) - 1) * 100 AS change_pct
    FROM historical_prices
)
SELECT c.name, ROUND(AVG(change_pct), 3) AS avg_daily_pct, COUNT(change_pct) AS changes_used
FROM daily
JOIN cryptocurrencies c USING (coin_id)
GROUP BY c.name
ORDER BY avg_daily_pct DESC;

-- 3. Highest average volume, last 30 days
SELECT c.name, ROUND(AVG(h.volume_usd)) AS avg_volume_usd
FROM historical_prices h
JOIN cryptocurrencies c USING (coin_id)
WHERE h.price_date >= CURRENT_DATE - 30
GROUP BY c.name
ORDER BY avg_volume_usd DESC NULLS LAST;

-- 4. Daily market summary (top 10 coins combined)
SELECT price_date, COUNT(*) AS coins,
       SUM(market_cap_usd) AS total_market_cap,
       SUM(volume_usd) AS total_volume
FROM historical_prices
GROUP BY price_date
ORDER BY price_date DESC
LIMIT 7;

-- 5. Monthly summary per coin (date-based analysis)
SELECT coin_id,
       DATE_TRUNC('month', price_date)::date AS month,
       ROUND(AVG(price_usd), 4) AS avg_price,
       MIN(price_usd) AS low,
       MAX(price_usd) AS high
FROM historical_prices
GROUP BY coin_id, month
ORDER BY coin_id, month;

-- 6. Data quality report
SELECT coin_id, issue_type, COUNT(*) AS issues
FROM data_quality_logs
GROUP BY coin_id, issue_type
ORDER BY coin_id, issues DESC;