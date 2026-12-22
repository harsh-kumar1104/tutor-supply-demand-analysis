# Business requirements document

**Project:** Tutor supply and matching analysis
**Sponsor:** Head of Marketplace Operations (illustrative)
**Scope:** All trial requests, offers and lessons, January to September 2026

## 1. Problem statement

Fewer parents get the trial time they ask for. Tutor recruitment has asked for 100 new tutors. The proposal assumes a shortage that nobody has measured.

| Belief | If true, the fix is | Who owns it |
|---|---|---|
| "We do not have enough tutors" | Recruit | Tutor recruitment |
| "Tutors do not respond" | Incentives, penalties | Tutor operations |
| "We ask the wrong tutors" | Change the matching rule | Product |

## 2. Stakeholders

| Stakeholder | Interest | Decision they own |
|---|---|---|
| Head of Marketplace Operations | Fill rate, tutor experience | Sponsor |
| Product manager, matching | Rule design | Calendar check, offer queue |
| Tutor recruitment | Hiring targets | Where to hire |
| Tutor operations | Calendars, response rates | Confirmation policy |
| Sales advisors | Fewer re-arranged trials | None, consulted |
| Finance | Cost of hiring against cost of build | Budget |

## 3. Objectives

| ID | Objective | Done when |
|---|---|---|
| O1 | Measure the fill rate and the cost of a miss | Reported by month, subject, region and hour |
| O2 | Count free tutors for each request | Every request has a number |
| O3 | Assign every miss to one cause | Causes add to 100% |
| O4 | Compare hiring with a rule change | Both run on the same requests |
| O5 | Find the true shortages | A list of subject, region and time cells |

## 4. Business requirements

| ID | Requirement | Priority |
|---|---|---|
| BR1 | One definition of "open tutor", agreed with operations | Must |
| BR2 | Correct handling of time zones and daylight saving | Must |
| BR3 | A replay that first reproduces what really happened | Must |
| BR4 | A planner that lets operations set its own cover target | Should |
| BR5 | No change to how tutors are paid | Must |

## 5. Functional and analytical requirements

| ID | Requirement | Delivered in |
|---|---|---|
| FR1 | Turn mixed calendar formats into an hourly grid | `sql/02_cleaning.sql` |
| FR2 | Check every offer against calendar and lessons | `sql/03_mart.sql` |
| FR3 | Stop the pipeline when a check fails | `python/02_run_sql.py` |
| FR4 | Filter by quarter, region and subject | HTML dashboard |
| AR1 | Classify each miss by cause | `q05` |
| AR2 | Hold subject, region, time and month constant | `py01` |
| AR3 | Calibrate the replay before using it | `py03` |

## 6. KPI definitions

| KPI | Definition |
|---|---|
| Open tutor | Teaches the subject, is active, has the hour open in the calendar and has no lesson at that time |
| Fill rate | Requests accepted for the time the parent asked for ÷ all requests |
| Moved | No tutor accepted. An advisor arranged another time |
| Lost | No tutor accepted and no other time was agreed |
| Acceptance rate | Offers accepted or allotted ÷ offers sent |
| Utilisation | Hours taught ÷ hours offered, last 13 weeks |

## 7. Acceptance

All validation checks pass, SQL and pandas agree, the replay of the current rule lands within 1 point of the recorded fill rate, and the workbook recalculates without errors.

## 8. Out of scope

Lead handling, student retention, tutor pay and marketing spend.
