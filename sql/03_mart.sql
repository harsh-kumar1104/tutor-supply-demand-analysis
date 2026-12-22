-- 03_mart.sql
-- Joins every offer to the tutor's calendar, converted to the tutor's own clock (daylight saving included).
SET timezone = 'UTC';
DROP SCHEMA IF EXISTS mart CASCADE; CREATE SCHEMA mart;

CREATE TABLE mart.offers AS
SELECT o.*, r.subject, r.slot_at, r.requested_at, (h.tutor_id IS NOT NULL) AS calendar_open,
       EXISTS (SELECT 1 FROM core.lessons l WHERE l.tutor_id = o.tutor_id AND l.start_at = r.slot_at) AS has_lesson,
       extract(hour FROM o.sent_at AT TIME ZONE t.timezone)::int AS sent_hour_local,
       count(*) OVER (PARTITION BY o.tutor_id ORDER BY o.sent_at RANGE BETWEEN interval '7 days' PRECEDING AND interval '1 second' PRECEDING) AS offers_prev_7d,
       (date '2026-09-30' - a.last_updated) AS calendar_age_days
FROM core.offers o JOIN core.requests r USING (request_id) JOIN core.tutors t ON t.tutor_id = o.tutor_id
LEFT JOIN core.tutor_hours h ON h.tutor_id = o.tutor_id AND h.isodow = extract(isodow FROM r.slot_at AT TIME ZONE t.timezone) AND h.hour_local = extract(hour FROM r.slot_at AT TIME ZONE t.timezone)
LEFT JOIN (SELECT DISTINCT ON (tutor_id) tutor_id, last_updated FROM core.tutor_hours ORDER BY tutor_id, last_updated DESC) a ON a.tutor_id = o.tutor_id;
CREATE INDEX ON mart.offers (request_id);

-- How many tutors COULD have taught each request: right subject, on the platform, calendar open, no lesson at that hour.
CREATE TABLE mart.requests AS
WITH supply AS (
    SELECT r.request_id, count(t.tutor_id) AS open_tutors
    FROM core.requests r
    LEFT JOIN core.tutors t ON t.subject = r.subject AND t.joined_date <= r.requested_at::date AND (t.left_date IS NULL OR t.left_date >= r.requested_at::date)
         AND EXISTS (SELECT 1 FROM core.tutor_hours h WHERE h.tutor_id = t.tutor_id AND h.isodow = extract(isodow FROM r.slot_at AT TIME ZONE t.timezone) AND h.hour_local = extract(hour FROM r.slot_at AT TIME ZONE t.timezone))
         AND NOT EXISTS (SELECT 1 FROM core.lessons l WHERE l.tutor_id = t.tutor_id AND l.start_at = r.slot_at)
    GROUP BY r.request_id),
off AS (SELECT request_id, count(*) AS offers, count(*) FILTER (WHERE calendar_open AND NOT has_lesson) AS offers_open, count(*) FILTER (WHERE wave = 1 AND calendar_open AND NOT has_lesson) AS first_wave_open FROM mart.offers GROUP BY 1)
SELECT r.*, date_trunc('month', r.requested_at)::date AS month, CASE WHEN r.country IN ('United States', 'Canada') THEN 'North America' WHEN r.country = 'United Kingdom' THEN 'United Kingdom' ELSE 'Asia-Pacific and Gulf' END AS region,
       extract(hour FROM r.slot_at AT TIME ZONE r.student_timezone)::int AS slot_hour_local, extract(isodow FROM r.slot_at AT TIME ZONE r.student_timezone)::int AS slot_isodow,
       CASE WHEN extract(isodow FROM r.slot_at AT TIME ZONE r.student_timezone) >= 6 THEN 'Weekend' WHEN extract(hour FROM r.slot_at AT TIME ZONE r.student_timezone) < 15 THEN 'Weekday before 15:00'
            WHEN extract(hour FROM r.slot_at AT TIME ZONE r.student_timezone) < 18 THEN 'Weekday 15:00-18:00' ELSE 'Weekday after 18:00' END AS time_block,
       r.outcome = 'Filled at requested time' AS filled, round(extract(epoch FROM r.allotted_at - r.requested_at) / 3600.0, 2) AS hours_to_allot,
       s.open_tutors, coalesce(o.offers, 0) AS offers, coalesce(o.offers_open, 0) AS offers_open, coalesce(o.first_wave_open, 0) AS first_wave_open,
       CASE WHEN r.outcome = 'Filled at requested time' THEN 'Filled' WHEN s.open_tutors = 0 THEN '1 No tutor open at that hour' WHEN coalesce(o.offers_open, 0) = 0 THEN '2 Open tutors existed, none was asked' ELSE '3 Open tutors asked, none accepted' END AS miss_reason
FROM core.requests r JOIN supply s USING (request_id) LEFT JOIN off o USING (request_id);
ALTER TABLE mart.requests ADD PRIMARY KEY (request_id);

-- One row per tutor: weekly hours offered, hours taught in the last 13 weeks, offers received.
CREATE TABLE mart.tutors AS
SELECT t.*, coalesce(h.weekly_hours, 0) AS weekly_hours, h.last_updated, coalesce(l.taught_hours, 0) AS taught_hours_13w, coalesce(l.lessons, 0) AS lessons_13w, coalesce(l.no_shows, 0) AS no_shows_13w, coalesce(l.booked, 0) AS booked_13w,
       coalesce(o.offers, 0) AS offers_13w, coalesce(o.open_offers, 0) AS open_offers_13w, coalesce(o.accepted, 0) AS accepted_13w, round(coalesce(l.taught_hours, 0) / nullif(h.weekly_hours * 13.0, 0), 4) AS utilisation
FROM core.tutors t
LEFT JOIN (SELECT tutor_id, count(*) AS weekly_hours, max(last_updated) AS last_updated FROM core.tutor_hours GROUP BY 1) h USING (tutor_id)
LEFT JOIN (SELECT tutor_id, sum(duration_min) FILTER (WHERE status = 'Completed') / 60.0 AS taught_hours, count(*) FILTER (WHERE status = 'Completed') AS lessons, count(*) FILTER (WHERE status = 'Tutor No Show') AS no_shows, count(*) AS booked
           FROM core.lessons WHERE start_at >= '2026-07-02+00' AND start_at < '2026-10-01+00' GROUP BY 1) l USING (tutor_id)
LEFT JOIN (SELECT tutor_id, count(*) AS offers, count(*) FILTER (WHERE calendar_open AND NOT has_lesson) AS open_offers, count(*) FILTER (WHERE response IN ('Accepted', 'Allotted')) AS accepted FROM mart.offers WHERE sent_at >= '2026-07-02+00' GROUP BY 1) o USING (tutor_id)
WHERE t.left_date IS NULL AND t.joined_date <= '2026-07-01';
ALTER TABLE mart.tutors ADD PRIMARY KEY (tutor_id);
ANALYZE;
