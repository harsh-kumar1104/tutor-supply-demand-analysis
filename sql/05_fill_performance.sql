-- 05_fill_performance.sql
-- Business question: how often do parents get the trial time they asked for, and what does a miss cost?

-- name: q01_monthly_fill
SELECT to_char(month, 'YYYY-MM') AS month, count(*) AS requests, round(100.0 * avg(filled::int), 1) AS filled_pct, round(100.0 * avg((outcome = 'Moved to another time')::int), 1) AS moved_pct,
       round(100.0 * avg((outcome = 'Lost, no tutor found')::int), 1) AS lost_pct, round((percentile_cont(0.5) WITHIN GROUP (ORDER BY hours_to_allot))::numeric, 1) AS median_hours_to_allot, round(avg(offers), 1) AS offers_per_request,
       round(100.0 * avg(filled::int) - 100.0 * first_value(avg(filled::int)) OVER (ORDER BY month), 1) AS change_since_january_pp
FROM mart.requests GROUP BY month ORDER BY month;

-- name: q02_subject_fill
SELECT subject, count(*) AS requests, round(100.0 * avg(filled::int), 1) AS filled_pct, round(avg(open_tutors), 1) AS open_tutors_per_request, round(avg(offers), 1) AS offers_per_request,
       round(100.0 * sum(offers_open) / sum(offers), 1) AS offers_to_open_tutors_pct, count(*) FILTER (WHERE NOT filled) AS missed, rank() OVER (ORDER BY count(*) FILTER (WHERE NOT filled) DESC) AS rank_by_missed
FROM mart.requests GROUP BY subject ORDER BY missed DESC;

-- name: q03_region_and_time
SELECT region, time_block, count(*) AS requests, round(100.0 * avg(filled::int), 1) AS filled_pct, round(avg(open_tutors), 1) AS open_tutors_per_request, round(100.0 * avg((open_tutors < 5)::int), 1) AS under_5_open_tutors_pct
FROM mart.requests GROUP BY region, time_block ORDER BY region, time_block;

-- name: q04_cost_of_a_miss
SELECT outcome, count(*) AS requests, round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS share_pct, round(100.0 * avg(trial_completed::int), 1) AS trial_completed_pct, round(100.0 * avg(became_customer::int), 1) AS became_customer_pct,
       round(sum(first_package_usd) / nullif(sum(became_customer::int), 0), 2) AS usd_per_customer, round((percentile_cont(0.5) WITHIN GROUP (ORDER BY hours_to_allot))::numeric, 1) AS median_hours_to_allot
FROM mart.requests GROUP BY outcome ORDER BY requests DESC;
