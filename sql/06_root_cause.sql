-- 06_root_cause.sql
-- Business question: are requests missed because there are too few tutors, or because the wrong tutors are asked?

-- name: q05_why_requests_are_missed
SELECT miss_reason, count(*) AS requests, round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS share_of_missed_pct, round(avg(open_tutors), 1) AS open_tutors, round(avg(offers), 1) AS tutors_asked, round(avg(offers_open), 1) AS open_tutors_asked
FROM mart.requests WHERE NOT filled GROUP BY miss_reason ORDER BY miss_reason;

-- name: q06_who_gets_the_offers
SELECT CASE WHEN NOT calendar_open THEN '1 Calendar closed at that hour' WHEN has_lesson THEN '2 Calendar open but already teaching' ELSE '3 Open and free' END AS tutor_state, count(*) AS offers, round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS share_pct,
       round(100.0 * avg((response IN ('Accepted', 'Allotted'))::int), 1) AS accepted_pct, round(100.0 * avg((response = 'Declined')::int), 1) AS declined_pct, round(100.0 * avg((response = 'Missed')::int), 1) AS no_response_pct
FROM mart.offers GROUP BY 1 ORDER BY 1;

-- name: q07_open_tutors_in_first_wave
-- The first wave always asks five tutors. What changes is how many of the five are open.
SELECT least(first_wave_open, 4) AS open_tutors_in_first_five, count(*) AS requests, round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS share_pct, round(100.0 * avg((filled AND offer_waves = 1)::int), 1) AS filled_in_first_wave_pct,
       round(100.0 * avg(filled::int), 1) AS filled_pct, round((percentile_cont(0.5) WITHIN GROUP (ORDER BY hours_to_allot))::numeric, 2) AS median_hours_to_allot
FROM mart.requests GROUP BY 1 ORDER BY 1;

-- name: q08_offer_fatigue
-- Open tutors only. Tutors who get many offers a week stop answering.
SELECT CASE WHEN offers_prev_7d <= 2 THEN '1 0-2' WHEN offers_prev_7d <= 5 THEN '2 3-5' WHEN offers_prev_7d <= 10 THEN '3 6-10' WHEN offers_prev_7d <= 20 THEN '4 11-20' ELSE '5 Over 20' END AS offers_in_last_7_days,
       count(*) AS offers, round(100.0 * avg((response IN ('Accepted', 'Allotted'))::int), 1) AS accepted_pct, round(100.0 * avg((response = 'Missed')::int), 1) AS no_response_pct
FROM mart.offers WHERE calendar_open AND NOT has_lesson GROUP BY 1 ORDER BY 1;

-- name: q09_stale_calendars
SELECT CASE WHEN calendar_age_days <= 30 THEN '1 Updated in last 30 days' WHEN calendar_age_days <= 120 THEN '2 31-120 days ago' ELSE '3 Over 120 days ago' END AS calendar_age, count(DISTINCT tutor_id) AS tutors, count(*) AS offers_to_open_tutors,
       round(100.0 * avg((response IN ('Accepted', 'Allotted'))::int), 1) AS accepted_pct
FROM mart.offers WHERE calendar_open AND NOT has_lesson GROUP BY 1 ORDER BY 1;

-- name: q10_offers_sent_at_night
SELECT CASE WHEN sent_hour_local < 7 THEN 'Midnight to 07:00 for the tutor' ELSE 'Daytime or evening' END AS tutor_local_time, count(*) AS offers_to_open_tutors, round(100.0 * count(*) / sum(count(*)) OVER (), 1) AS share_pct,
       round(100.0 * avg((response IN ('Accepted', 'Allotted'))::int), 1) AS accepted_pct FROM mart.offers WHERE calendar_open AND NOT has_lesson GROUP BY 1 ORDER BY 1;

-- name: q11_acceptance_table
-- Input to python/04_rule_simulation.py: how often a tutor says yes, by state, recent offer load and local time.
SELECT (calendar_open AND NOT has_lesson)::int AS open, least(offers_prev_7d / 3, 9) AS load_band, (sent_hour_local < 7)::int AS night, count(*) AS offers, round(avg((response IN ('Accepted', 'Allotted'))::int), 4) AS accept_rate
FROM mart.offers GROUP BY 1, 2, 3 ORDER BY 1, 2, 3;
