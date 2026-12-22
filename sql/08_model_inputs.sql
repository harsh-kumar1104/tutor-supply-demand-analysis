-- 08_model_inputs.sql
-- Figures the Excel impact model starts from.

-- name: q18_impact_baseline
SELECT count(*) AS requests_9_months, round(count(*) * 12.0 / 9) AS requests_per_year, round(100.0 * avg(filled::int), 1) AS filled_pct,
       count(*) FILTER (WHERE outcome = 'Moved to another time') AS moved, count(*) FILTER (WHERE outcome = 'Lost, no tutor found') AS lost,
       round(avg(became_customer::int) FILTER (WHERE filled), 4) AS customer_rate_filled, round(avg(became_customer::int) FILTER (WHERE outcome = 'Moved to another time'), 4) AS customer_rate_moved,
       round(sum(first_package_usd) / sum(became_customer::int), 2) AS usd_per_customer FROM mart.requests;

-- name: q19_cover_by_cell
SELECT subject, region, time_block, count(*) AS requests, round(avg(open_tutors), 1) AS open_tutors, count(*) FILTER (WHERE filled) AS filled FROM mart.requests GROUP BY 1, 2, 3 ORDER BY 1, 2, 3;
