# Findings

Every figure comes from a named query. The matching file is in [`query_results`](query_results).

## 1. Fill rate is slipping as demand grows

| | January | September |
|---|---:|---:|
| Trial requests | 1,959 | 2,798 |
| Filled at requested time | 84.1% | 79.9% |
| Moved to another time | 13.1% | 16.7% |
| Lost | 2.9% | 3.4% |
| Offers per request | 11.7 | 12.5 |

Source: `q01`.

## 2. A miss costs customers

| Outcome | Requests | Trial completed | Became a customer |
|---|---:|---:|---:|
| Filled at requested time | 15,799 | 77.7% | 23.9% |
| Moved to another time | 2,844 | 62.6% | 18.7% |
| Lost | 725 | 0% | 0% |

Moved requests also take a median of 18.9 hours to settle, against 2.3 hours (`q04`).

## 3. Supply is there

Each request had 17 open tutors on average. Among 3,569 misses, 12 had none (`q05`). Math has the most misses (1,063) and also the most open tutors, 30.7 per request (`q02`).

## 4. Offers go to the wrong people

| Tutor at that hour | Share of offers | Accepted |
|---|---:|---:|
| Calendar closed | 84.0% | 3.8% |
| Open but already teaching | 2.3% | 3.7% |
| **Open and free** | **13.7%** | **34.0%** |

Source: `q06`. In 49.1% of requests, none of the first five tutors asked was open (`q07`).

## 5. Popular tutors are worn out

| Offers in the last 7 days | Accepted by open tutors |
|---|---:|
| 0 to 2 | 52.6% |
| 3 to 5 | 45.6% |
| 6 to 10 | 40.0% |
| 11 to 20 | 30.9% |
| Over 20 | 22.2% |

Source: `q08`. The top fifth of tutors receive 70.2% of offers, 19.9 a week each. The bottom two fifths together receive 2.0% (`q14`).

## 6. Tutor time is mostly unused

Active tutors offer 27,532 hours a week and teach 3,553, which is 12.9% (`q12`). The busiest tenth teaches 24.4% of all hours (`q13`). Low use is normal in a marketplace where tutors open hours freely, but it rules out a general shortage.

## 7. Where cover really is thin

Three cells with at least 40 requests average 5 open tutors or fewer: French, Biology and Piano, all on weekdays from 15:00 to 18:00 in Asia-Pacific and the Gulf (`q17`).
