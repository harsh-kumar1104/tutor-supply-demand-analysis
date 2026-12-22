-- 04_quality_checks.sql
-- Defects counted on the raw tables, then pass or fail checks on the clean ones.

-- name: dq01_defect_summary
SELECT * FROM (VALUES
 (1, 'tutors', 'Exact duplicate rows', (SELECT count(*) - count(DISTINCT t.*) FROM raw.tutors t), 'Keep one row'),
 (2, 'availability', 'Exact duplicate rows', (SELECT count(*) - count(DISTINCT a.*) FROM raw.availability a), 'Keep one row'),
 (3, 'availability', '12-hour clock format', (SELECT count(*) FROM (SELECT DISTINCT * FROM raw.availability) a WHERE start_local LIKE '%M'), 'Parse both formats to an hour'),
 (4, 'availability', 'End time earlier than start', (SELECT count(*) FROM (SELECT DISTINCT * FROM raw.availability) a WHERE extract(hour FROM end_local::time) <> 0 AND end_local::time < start_local::time), 'Swap start and end'),
 (5, 'requests', 'Exact duplicate rows', (SELECT count(*) - count(DISTINCT r.*) FROM raw.requests r), 'Keep one row'),
 (6, 'requests', 'Missing student time zone', (SELECT count(DISTINCT request_id) FROM raw.requests WHERE student_timezone IS NULL), 'Use the most common zone for the country'),
 (7, 'offers', 'Exact duplicate rows', (SELECT count(*) - count(DISTINCT o.*) FROM raw.offers o), 'Keep one row'),
 (8, 'offers', 'Response stamped before the offer', (SELECT count(DISTINCT offer_id) FROM raw.offers WHERE responded_at_utc::timestamp < sent_at_utc::timestamp), 'Blank the response time, keep the answer'),
 (9, 'lessons', 'Exact duplicate rows', (SELECT count(*) - count(DISTINCT l.*) FROM raw.lessons l), 'Keep one row'),
 (10, 'lessons', 'Duration over 5 hours', (SELECT count(DISTINCT lesson_id) FROM raw.lessons WHERE duration_min::int >= 300), 'Reset to the standard 55 minutes')
) v(n, table_name, defect, affected, treatment) ORDER BY n;

-- name: qa01_validation_checks
WITH c(n, check_name, expected, actual) AS (VALUES
 (1, 'Unique raw tutors = clean tutors', (SELECT count(DISTINCT tutor_id) FROM raw.tutors), (SELECT count(*) FROM core.tutors)),
 (2, 'Unique raw requests = requests in mart', (SELECT count(DISTINCT request_id) FROM raw.requests), (SELECT count(*) FROM mart.requests)),
 (3, 'Unique raw offers = offers in mart', (SELECT count(DISTINCT offer_id) FROM raw.offers), (SELECT count(*) FROM mart.offers)),
 (4, 'Unique raw lessons = clean lessons', (SELECT count(DISTINCT lesson_id) FROM raw.lessons), (SELECT count(*) FROM core.lessons)),
 (5, 'Offers summed by request = offers in total', (SELECT count(*) FROM core.offers), (SELECT sum(offers)::bigint FROM mart.requests)),
 (6, 'Requests with a subject no tutor teaches', 0, (SELECT count(*) FROM core.requests r WHERE NOT EXISTS (SELECT 1 FROM core.tutors t WHERE t.subject = r.subject))),
 (7, 'Unmapped offer responses', 0, (SELECT count(*) FROM core.offers WHERE response NOT IN ('Missed', 'Declined', 'Accepted', 'Allotted'))),
 (8, 'Unmapped lesson statuses', 0, (SELECT count(*) FROM core.lessons WHERE status NOT IN ('Completed', 'Student No Show', 'Tutor No Show', 'Cancelled by Student', 'Cancelled by Tutor'))),
 (9, 'Offer subject differs from request subject', 0, (SELECT count(*) FROM core.offers o JOIN core.tutors t USING (tutor_id) JOIN core.requests r USING (request_id) WHERE t.subject <> r.subject)),
 (10, 'Requests with more than one allotted offer', 0, (SELECT count(*) FROM (SELECT request_id FROM core.offers WHERE response = 'Allotted' GROUP BY 1 HAVING count(*) > 1) x)),
 (11, 'Filled requests = requests with an allotted offer', (SELECT count(*) FROM mart.requests WHERE filled), (SELECT count(DISTINCT request_id) FROM core.offers WHERE response = 'Allotted')),
 (12, 'Allotted before the request was made', 0, (SELECT count(*) FROM core.requests WHERE allotted_at < requested_at)),
 (13, 'Customers without a completed trial', 0, (SELECT count(*) FROM core.requests WHERE became_customer AND NOT trial_completed)),
 (14, 'Lost requests with a completed trial', 0, (SELECT count(*) FROM core.requests WHERE outcome = 'Lost, no tutor found' AND trial_completed)),
 (15, 'Lessons longer than 3 hours', 0, (SELECT count(*) FROM core.lessons WHERE duration_min > 180)),
 (16, 'Tutor hours outside 0 to 23', 0, (SELECT count(*) FROM core.tutor_hours WHERE hour_local NOT BETWEEN 0 AND 23)))
SELECT n, check_name, expected, actual, CASE WHEN expected = actual THEN 'PASS' ELSE 'FAIL' END AS result FROM c ORDER BY n;
