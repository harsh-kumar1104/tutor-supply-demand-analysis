-- 01_schema_and_load.sql
-- Loads every export as plain text, so the audit sees the data as it arrived.
-- Run from the repository root:  psql -d tutor_supply -f sql/01_schema_and_load.sql
SET timezone = 'UTC';
DROP SCHEMA IF EXISTS raw CASCADE; CREATE SCHEMA raw;
CREATE TABLE raw.tutors (tutor_id text, subject text, tutor_country text, timezone text, is_supertutor text, avg_rating text, hourly_rate_usd text, joined_date text, left_date text);
CREATE TABLE raw.availability (tutor_id text, weekday text, start_local text, end_local text, last_updated text);
CREATE TABLE raw.requests (request_id text, requested_at_utc text, subject text, country text, student_timezone text, preferred_start_utc text, offer_waves text, outcome text,
    allotted_at_utc text, allotted_tutor_id text, trial_completed text, became_customer text, first_package_usd text);
CREATE TABLE raw.offers (offer_id text, request_id text, tutor_id text, wave text, sent_at_utc text, responded_at_utc text, response text);
CREATE TABLE raw.lessons (lesson_id text, tutor_id text, student_id text, subject text, start_utc text, duration_min text, status text);
\copy raw.tutors       FROM 'data/raw/tutors_raw.csv' WITH (FORMAT csv, HEADER true)
\copy raw.availability FROM 'data/raw/tutor_availability_raw.csv' WITH (FORMAT csv, HEADER true)
\copy raw.requests     FROM PROGRAM 'gzip -dc data/raw/trial_requests_raw.csv.gz' WITH (FORMAT csv, HEADER true)
\copy raw.offers       FROM PROGRAM 'gzip -dc data/raw/tutor_offers_raw.csv.gz' WITH (FORMAT csv, HEADER true)
\copy raw.lessons      FROM PROGRAM 'gzip -dc data/raw/lessons_raw.csv.gz' WITH (FORMAT csv, HEADER true)
