# Recommendations and expected impact

Observed results are in [findings](../analysis/findings.md). Everything about the future on this page is a projection.

## Options compared

Each option replays the same 19,368 requests (`py02`). Replaying the current rule gives 81.0% filled against 81.6% recorded (`py03`), so the replay is close enough to compare options.

| Option | New tutors | Fill rate | Offers per request |
|---|---:|---:|---:|
| A. Current rule | 0 | 81.0% | 11.9 |
| B. Current rule plus 100 new tutors | 100 | 82.7% | 11.6 |
| **C. Ask only tutors who are open** | **0** | **98.3%** | **5.1** |
| D. C, and rotate offers to tutors asked less often | 0 | 98.3% | 5.0 |
| E. D, and keep calendars under 120 days old | 0 | 98.9% | 4.9 |

## 1. Check the calendar before sending an offer

**Why.** 86% of offers go to tutors who cannot teach then.
**How.** Filter the candidate list by calendar and booked lessons, then rank as today.
**Test.** Assign requests at random, half to each rule, for 4 weeks. At September volume that is about 1,300 requests per arm, enough to detect a rise from 80% to 85% with 90% power.
**Risk.** Tutors who never update their calendar would stop getting offers. Tell them two weeks before launch.

## 2. Spread the offers

**Why.** Rotation adds little to the fill rate, but it protects tutors. The top fifth now get about 20 offers a week, and acceptance halves at that level.
**How.** Lower a tutor's rank for each offer received in the last 7 days.

## 3. Confirm calendars every 90 days

**Why.** 47% of active tutors have not touched their hours for 120 days, and they accept 28% of offers instead of 40%.
**How.** An in-app prompt. Pause offers after 120 days without a confirmation.

## 4. Hold night-time offers

**Why.** 28% of offers to open tutors arrive between midnight and 07:00 for them, and acceptance is less than half the daytime rate.
**How.** Queue the offer until 07:00, unless the lesson is within 24 hours.

## 5. Hire for the thin spots only

**Why.** 100 tutors would cost about $9,000 to bring on board and return about $2,300 in contribution. The [hiring planner](../excel/tutor_supply_model.xlsx) shows that 4 tutors in two cells reach the target of 5 open tutors.

## Expected impact in one year

| | Hire 100 | Calendar check, 40% of gain | Calendar check, 60% | Calendar check, 80% |
|---|---:|---:|---:|---:|
| Extra requests filled | 263 | 1,787 | 2,681 | 3,574 |
| Extra customers | 24 | 160 | 240 | 320 |
| First-package value | $6,500 | $44,100 | $66,200 | $88,300 |
| Net gain, year 1 | -$6,400 | $11,400 | $20,100 | $28,800 |

**What has to be true**

- The platform keeps 35% of package value after tutor pay (assumption).
- The build costs $6,000 and hiring costs $90 per tutor (assumptions).
- Real tutors deliver 60% of the simulated gain in the base case.

Later purchases are not counted, so the value per customer is conservative.

## Monitoring

| Signal | Check | Act when |
|---|---|---|
| Offers that reach an open tutor | Daily | Below 95% after launch |
| Fill rate by subject and region | Weekly | Below 90% |
| Offers per tutor, top fifth | Weekly | Above 10 |
| Calendars older than 120 days | Monthly | Above 10% of tutors |
| Open tutors per request by cell | Monthly | Below 5 with 40 or more requests |
