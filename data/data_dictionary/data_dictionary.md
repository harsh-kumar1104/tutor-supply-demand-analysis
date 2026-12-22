# Data dictionary

All tables are synthetic. Large files are gzip-compressed CSV; the first 200 rows of each are in [`data/raw/samples`](../raw/samples).

## Relationships

```mermaid
erDiagram
    TRIAL_REQUESTS ||--o{ TUTOR_OFFERS : "is offered in"
    TUTORS ||--o{ TUTOR_OFFERS : "receives"
    TUTORS ||--o{ AVAILABILITY : "opens"
    TUTORS ||--o{ LESSONS : "teaches"
    TRIAL_REQUESTS { text request_id PK
                     text allotted_tutor_id FK }
    TUTORS { text tutor_id PK }
    TUTOR_OFFERS { text offer_id PK
                   text request_id FK
                   text tutor_id FK }
    AVAILABILITY { text tutor_id FK
                   text weekday }
    LESSONS { text lesson_id PK
              text tutor_id FK }
```

## Raw tables

### `trial_requests_raw.csv.gz` (19,542 rows)

| Column | Meaning | Known issues |
|---|---|---|
| `request_id` | Request ID | Exact duplicates |
| `requested_at_utc` | When the parent asked | None |
| `subject`, `country` | Subject and student country | Spelling variants |
| `student_timezone` | IANA time zone | 220 blank |
| `preferred_start_utc` | The time the parent asked for | None |
| `offer_waves` | Rounds of five offers used, 1 to 4 | None |
| `outcome` | Filled at requested time, Moved to another time, or Lost | None |
| `allotted_at_utc`, `allotted_tutor_id` | When and to whom it was allotted | Blank when lost |
| `trial_completed`, `became_customer` | 1 or 0 | None |
| `first_package_usd` | First purchase | Blank when none |

### `tutor_offers_raw.csv.gz` (236,857 rows)

| Column | Meaning | Known issues |
|---|---|---|
| `offer_id` | Offer ID | Exact duplicates |
| `request_id`, `tutor_id` | Links | None |
| `wave` | Round, 1 to 4 | None |
| `sent_at_utc`, `responded_at_utc` | Times | Some responses stamped before the offer |
| `response` | Allotted, Accepted (another tutor was faster), Declined, Missed | Spelling variants |

### `tutor_availability_raw.csv` (7,337 rows)

| Column | Meaning | Known issues |
|---|---|---|
| `tutor_id` | Tutor | Exact duplicates |
| `weekday` | Day in the tutor's time zone | Short and long names |
| `start_local`, `end_local` | Block in the tutor's own clock. An end of `00:00` means midnight | 12-hour and 24-hour formats, some blocks reversed |
| `last_updated` | Last time the tutor edited the calendar | None |

### `lessons_raw.csv.gz` (159,965 rows)

| Column | Meaning | Known issues |
|---|---|---|
| `lesson_id` | Lesson ID | Exact duplicates |
| `tutor_id`, `student_id` | Links | None |
| `subject`, `status` | Subject and result | Spelling variants |
| `start_utc` | Start time | None |
| `duration_min` | Minutes | Over 5 hours when the room was left open |

### `tutors_raw.csv` (1,437 rows)

`tutor_id`, `subject`, `tutor_country`, `timezone`, `is_supertutor`, `avg_rating`, `hourly_rate_usd`, `joined_date`, `left_date`.

## Processed tables

| File | One row is | Use |
|---|---|---|
| `requests.csv.gz` | a request (19,368) | Fill rate, causes, cover |
| `tutors.csv.gz` | an active tutor (1,130) | Utilisation, offer load |

Fields that are not self-explanatory in `requests`:

| Column | Meaning |
|---|---|
| `open_tutors` | Tutors who could have taught the request |
| `offers_open` | Offers that reached one of them |
| `first_wave_open` | Open tutors among the first five asked |
| `miss_reason` | Filled, or one of three causes |

## Planted defects

[`injected_defects.csv`](injected_defects.csv) lists what the generator added. The audit query `dq01` finds the defects without reading that file. Counts can differ slightly: a reversed block that ends at midnight looks like a normal one.
