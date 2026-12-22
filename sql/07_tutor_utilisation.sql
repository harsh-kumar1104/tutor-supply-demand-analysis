-- 07_tutor_utilisation.sql
-- Business question: how much of the tutor time on offer is used, and by how many tutors?
-- Window: the 13 weeks from 2 July to 30 September 2026, tutors active for the whole period.

-- name: q12_utilisation_summary
SELECT count(*) AS active_tutors, sum(weekly_hours) AS hours_offered_per_week, round(sum(taught_hours_13w) / 13) AS hours_taught_per_week, round(100.0 * sum(taught_hours_13w) / (sum(weekly_hours) * 13), 1) AS utilisation_pct,
       count(*) FILTER (WHERE lessons_13w = 0) AS tutors_with_no_lessons, round(100.0 * avg((lessons_13w = 0)::int), 1) AS no_lessons_pct FROM mart.tutors;

-- name: q13_lesson_concentration
-- Tutors ranked by hours taught, cut into tenths.
WITH d AS (SELECT *, ntile(10) OVER (ORDER BY taught_hours_13w DESC, tutor_id) AS decile FROM mart.tutors)
SELECT decile, count(*) AS tutors, round(sum(taught_hours_13w)) AS hours_taught, round(100.0 * sum(taught_hours_13w) / sum(sum(taught_hours_13w)) OVER (), 1) AS share_pct, round(100.0 * sum(sum(taught_hours_13w)) OVER (ORDER BY decile) / sum(sum(taught_hours_13w)) OVER (), 1) AS running_share_pct,
       round(100.0 * sum(taught_hours_13w) / (sum(weekly_hours) * 13), 1) AS utilisation_pct, round(sum(offers_13w)::numeric / count(*) / 13, 1) AS offers_per_tutor_week FROM d GROUP BY decile ORDER BY decile;

-- name: q14_offer_concentration
-- Do offers go to the tutors who are open, or to the same popular few?
WITH d AS (SELECT *, ntile(5) OVER (ORDER BY offers_13w DESC, tutor_id) AS fifth FROM mart.tutors)
SELECT fifth, count(*) AS tutors, round(100.0 * sum(offers_13w) / sum(sum(offers_13w)) OVER (), 1) AS share_of_offers_pct, round(sum(offers_13w)::numeric / count(*) / 13, 1) AS offers_per_tutor_week, round(100.0 * sum(open_offers_13w) / nullif(sum(offers_13w), 0), 1) AS offers_when_open_pct,
       round(100.0 * sum(accepted_13w) / nullif(sum(offers_13w), 0), 1) AS accepted_pct FROM d GROUP BY fifth ORDER BY fifth;

-- name: q15_idle_tutors
SELECT CASE WHEN lessons_13w = 0 AND open_offers_13w = 0 THEN '1 No lessons, never asked while open' WHEN lessons_13w = 0 THEN '2 No lessons, asked while open' ELSE '3 Teaching' END AS tutor_group, count(*) AS tutors, round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS share_pct,
       sum(weekly_hours) AS hours_offered_per_week, round(avg(avg_rating), 2) AS avg_rating FROM mart.tutors GROUP BY 1 ORDER BY 1;

-- name: q16_open_tutors_by_hour
-- For each hour a parent in each region might want: requests, tutors open, fill rate.
SELECT region, slot_hour_local AS hour, count(*) AS requests, round(avg(open_tutors), 1) AS open_tutors, round(100.0 * avg(filled::int), 1) AS filled_pct FROM mart.requests GROUP BY 1, 2 ORDER BY 1, 2;

-- name: q17_thin_cover_cells
-- The few places where hiring IS the answer: fewer than 5 open tutors on average and at least 40 requests.
SELECT subject, region, time_block, count(*) AS requests, round(avg(open_tutors), 1) AS open_tutors, round(100.0 * avg(filled::int), 1) AS filled_pct, count(*) FILTER (WHERE NOT filled) AS missed, ceil(5 - avg(open_tutors)) AS tutors_to_reach_5_open
FROM mart.requests GROUP BY 1, 2, 3 HAVING count(*) >= 40 AND avg(open_tutors) < 5 ORDER BY open_tutors;
