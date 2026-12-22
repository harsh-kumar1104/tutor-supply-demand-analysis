# How the synthetic data was made

Code: [`python/01_generate_dataset.py`](../python/01_generate_dataset.py). Fixed seed, so every run gives the same files.

## Principle

Behaviour is simulated and the metrics are left to emerge. The generator holds no fill rate. It holds a matching rule, and the fill rate is what that rule produces.

## Steps

1. **Tutors.** 1,420 tutors in eight countries. Science and coding lean toward India, Spanish toward Mexico and Spain. Each tutor opens 3 to 7 days a week in local hours.
2. **Regular lessons.** Weekly lesson series fill part of each calendar. Popular tutors get more.
3. **Requests.** Demand grows about 3% a month with a back-to-school peak. Parents ask for a time between 09:00 and 21:00 on their own clock.
4. **The rule.** Five tutors at a time, ranked by popularity, a boost for new tutors and some randomness. Two hours per round, up to four rounds. Calendars are not checked.
5. **Responses.** A tutor who is free usually says yes. The chance falls with recent offers and at night. Some tutors with old calendars are not really free. A tutor who is not open rarely accepts.
6. **Outcomes.** Trials held at the requested time are completed and convert more often than moved ones.
7. **Mess.** Defects common in real exports are added and counted.

## Main assumptions

| Assumption | Value |
|---|---|
| Free tutor accepts, before fatigue | 80% |
| Tutor who is not open accepts | 7.5% |
| Old calendars that are wrong | 30% |
| Trial completed, requested time and moved | 77.5% and 63.5% |
| Completed trial becomes a customer | 30.5% |
| Unfilled requests that are moved, not lost | 80% |

## What this means for the findings

The calendar-blind rule was built in, so discovering it is not news about the real world. What the project demonstrates is the method: measuring supply for every request, assigning each miss to a cause, calibrating a replay and comparing a hiring plan with a rule change.
