# Root cause analysis

## The question

A request is missed when no tutor accepts it. Either no suitable tutor was free, or free tutors were not asked, or they were asked and said no.

## Every miss, by cause

| Cause | Misses | Share | Open tutors available | Open tutors asked |
|---|---:|---:|---:|---:|
| No tutor open at that hour | 12 | 0.3% | 0.0 | 0.0 |
| Open tutors existed, none was asked | 678 | 19.0% | 9.4 | 0.0 |
| Open tutors were asked, none accepted | 2,879 | 80.7% | 17.9 | 2.3 |

Source: `q05`. In the largest group the platform asked 20 tutors, and only 2.3 of them could have said yes. Nearly 18 could.

## Does this hold when other things are equal?

A regression on first-round results holds subject, region, time block, month and market supply constant (`py01`).

| Open tutors among the first five | Filled in the first round, adjusted |
|---|---:|
| 0 | 15.9% |
| 1 | 40.2% |
| 2 | 57.1% |
| 3 | 69.4% |

One extra open tutor somewhere in the market has an odds ratio of 1.0, which means no effect. A tutor who is never asked cannot help.

## Five whys

1. **Why are requests missed?** Nobody accepts.
2. **Why does nobody accept?** Five out of six people asked cannot teach at that hour.
3. **Why are they asked?** The rule ranks by popularity and does not read the calendar.
4. **Why does it get worse with growth?** More requests mean more offers to the same popular tutors, and acceptance falls from 53% to 22% as weekly offers pile up.
5. **Why was it not noticed?** Fill rate was reported alone. Nobody reported how many offers reached a tutor who was free.

**Root cause:** the matching rule sends offers without checking availability.

## Contributing causes

| Cause | Evidence |
|---|---|
| Old calendars | 27.9% acceptance after 120 days without an update, 40.1% at 31 to 120 days (`q09`) |
| Night-time offers | 17.5% acceptance between midnight and 07:00, 40.3% at other times (`q10`) |

## Explanations tested and set aside

| Explanation | Test | Verdict |
|---|---|---|
| Too few tutors | Open tutors counted for every request | True for 0.3% of misses |
| Hard subjects | Math misses most and has the most open tutors | Not supported |
| North American evenings are uncovered | 18 open tutors per request after 18:00, fill rate 82.6% (`q03`) | Not supported |
