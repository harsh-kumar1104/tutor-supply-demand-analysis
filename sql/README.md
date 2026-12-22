# Query index

Run the files in number order. `python/02_run_sql.py` does this and saves each named query to `analysis/query_results/`.

| File | Purpose |
|---|---|
| `01_schema_and_load.sql` | Loads the exports as plain text |
| `02_cleaning.sql` | Typed tables with keys, calendars as one row per tutor, weekday and hour |
| `03_mart.sql` | Every offer checked against the tutor's calendar, every request with its count of open tutors |
| `04_quality_checks.sql` | `dq01` defects, `qa01` 16 pass or fail checks |

| Query | Business question |
|---|---|
| `q01_monthly_fill` | Is the fill rate falling as demand grows? |
| `q02_subject_fill` | Which subjects miss most? |
| `q03_region_and_time` | Which regions and time blocks are hardest to fill? |
| `q04_cost_of_a_miss` | What happens to requests that are moved or lost? |
| `q05_why_requests_are_missed` | Shortage, or matching failure? |
| `q06_who_gets_the_offers` | How many offers reach a tutor who can teach then? |
| `q07_open_tutors_in_first_wave` | How much does one more open tutor in the first five help? |
| `q08_offer_fatigue` | Do tutors stop answering when asked often? |
| `q09_stale_calendars` | Do old calendars lower acceptance? |
| `q10_offers_sent_at_night` | How many offers arrive while the tutor sleeps? |
| `q11_acceptance_table` | Input for the rule simulation |
| `q12_utilisation_summary` | How much of the time on offer is used? |
| `q13_lesson_concentration` | Do a few tutors do most of the teaching? |
| `q14_offer_concentration` | Are the same tutors asked again and again? |
| `q15_idle_tutors` | Who has no lessons, and were they ever asked? |
| `q16_open_tutors_by_hour` | When is cover thin? |
| `q17_thin_cover_cells` | Where is hiring the right answer? |
| `q18_impact_baseline`, `q19_cover_by_cell` | Inputs for the Excel model |
