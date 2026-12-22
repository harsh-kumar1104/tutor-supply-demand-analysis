-- 02_cleaning.sql
-- Typed tables with keys. Raw data is never changed; every fix is visible here.
SET timezone = 'UTC';
DROP SCHEMA IF EXISTS core CASCADE; CREATE SCHEMA core;

CREATE TABLE core.map_label (field text, raw_value text, clean_value text, PRIMARY KEY (field, raw_value));
INSERT INTO core.map_label VALUES
 ('subject','maths','Math'),('subject','cs','Computer Science'),('subject','comp sci','Computer Science'),('subject','ap calc','AP Calculus'),('subject','sat prep','SAT'),('subject','esl','English'),('subject','physics','Physics'),('subject','spanish','Spanish'),('subject','math','Math'),
 ('country','usa','United States'),('country','us','United States'),('country','uk','United Kingdom'),('country','gb','United Kingdom'),('country','uae','United Arab Emirates'),
 ('response','missed','Missed'),('response','no response','Missed'),('response','expired','Missed'),('response','declined','Declined'),('response','rejected','Declined'),('response','accepted','Accepted'),('response','allotted','Allotted'),
 ('status','completed','Completed'),('status','done','Completed'),('status','student no show','Student No Show'),('status','sns','Student No Show'),('status','tutor no show','Tutor No Show'),('status','tns','Tutor No Show'),
 ('status','cancelled by student','Cancelled by Student'),('status','canceled by student','Cancelled by Student'),('status','cancelled by tutor','Cancelled by Tutor');
-- Labels without a mapping are already clean, so the fallback is the trimmed value itself.
CREATE FUNCTION core.clean(f text, v text) RETURNS text LANGUAGE sql STABLE AS
$$ SELECT coalesce((SELECT clean_value FROM core.map_label WHERE field = f AND raw_value = lower(trim(v))), trim(v)) $$;

CREATE TABLE core.tutors AS
SELECT DISTINCT tutor_id, subject, core.clean('country', tutor_country) AS tutor_country, timezone, is_supertutor = 'Y' AS is_supertutor, avg_rating::numeric AS avg_rating,
       hourly_rate_usd::numeric AS hourly_rate_usd, joined_date::date, left_date::date FROM raw.tutors;
ALTER TABLE core.tutors ADD PRIMARY KEY (tutor_id);

-- Calendars arrive as blocks in the tutor's own clock, in 24-hour and 12-hour formats. A block that ends before it starts was typed the wrong way round.
-- The result is one row per tutor, weekday and hour, which makes "is this tutor open?" a simple join.
CREATE TABLE core.tutor_hours AS
WITH b AS (
    SELECT DISTINCT tutor_id, CASE left(weekday, 3) WHEN 'Mon' THEN 1 WHEN 'Tue' THEN 2 WHEN 'Wed' THEN 3 WHEN 'Thu' THEN 4 WHEN 'Fri' THEN 5 WHEN 'Sat' THEN 6 WHEN 'Sun' THEN 7 END AS isodow,
           extract(hour FROM start_local::time)::int AS h1, extract(hour FROM end_local::time)::int AS h2, last_updated::date AS last_updated FROM raw.availability),
f AS (SELECT tutor_id, isodow, last_updated, CASE WHEN h2 <> 0 AND h2 < h1 THEN h2 ELSE h1 END AS h_from, CASE WHEN h2 = 0 THEN 24 WHEN h2 < h1 THEN h1 ELSE h2 END AS h_to FROM b)
SELECT DISTINCT tutor_id, isodow, h AS hour_local, last_updated FROM f CROSS JOIN LATERAL generate_series(h_from, h_to - 1) h;
ALTER TABLE core.tutor_hours ADD PRIMARY KEY (tutor_id, isodow, hour_local), ADD FOREIGN KEY (tutor_id) REFERENCES core.tutors;

-- A missing time zone is filled with the most common one for that country.
CREATE TABLE core.requests AS
WITH d AS (SELECT DISTINCT * FROM raw.requests),
tz AS (SELECT DISTINCT ON (c) c, student_timezone FROM (SELECT core.clean('country', country) AS c, student_timezone, count(*) AS n FROM d WHERE student_timezone IS NOT NULL GROUP BY 1, 2) x ORDER BY c, n DESC)
SELECT request_id, requested_at_utc::timestamp AT TIME ZONE 'UTC' AS requested_at, core.clean('subject', subject) AS subject, core.clean('country', country) AS country,
       coalesce(d.student_timezone, tz.student_timezone) AS student_timezone, d.student_timezone IS NULL AS tz_was_missing, preferred_start_utc::timestamp AT TIME ZONE 'UTC' AS slot_at,
       offer_waves::int, outcome, allotted_at_utc::timestamp AT TIME ZONE 'UTC' AS allotted_at, allotted_tutor_id, trial_completed = '1' AS trial_completed, became_customer = '1' AS became_customer, coalesce(first_package_usd::numeric, 0) AS first_package_usd
FROM d LEFT JOIN tz ON tz.c = core.clean('country', d.country);
ALTER TABLE core.requests ADD PRIMARY KEY (request_id);

CREATE TABLE core.offers AS
SELECT DISTINCT offer_id, request_id, tutor_id, wave::int, sent_at_utc::timestamp AT TIME ZONE 'UTC' AS sent_at,
       CASE WHEN responded_at_utc::timestamp >= sent_at_utc::timestamp THEN responded_at_utc::timestamp AT TIME ZONE 'UTC' END AS responded_at, core.clean('response', response) AS response FROM raw.offers;
ALTER TABLE core.offers ADD PRIMARY KEY (offer_id), ADD FOREIGN KEY (request_id) REFERENCES core.requests, ADD FOREIGN KEY (tutor_id) REFERENCES core.tutors;
CREATE INDEX ON core.offers (request_id); CREATE INDEX ON core.offers (tutor_id, sent_at);

CREATE TABLE core.lessons AS
SELECT DISTINCT lesson_id, tutor_id, student_id, core.clean('subject', subject) AS subject, start_utc::timestamp AT TIME ZONE 'UTC' AS start_at,
       CASE WHEN duration_min::int >= 300 THEN 55 ELSE duration_min::int END AS duration_min, core.clean('status', status) AS status FROM raw.lessons;
ALTER TABLE core.lessons ADD PRIMARY KEY (lesson_id), ADD FOREIGN KEY (tutor_id) REFERENCES core.tutors;
CREATE INDEX ON core.lessons (tutor_id, start_at);
ANALYZE;
