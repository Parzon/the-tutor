# 4. The model only rewords the first two hints, and is off unless asked for

Date: 2026-12-29

**Situation.** A hint that speaks to the learner's own try reads better than a fixed one. A local 30B model may give the answer away, although it is told not to.

**Measured** with Glimmer at low effort, one hint for each case. Every hint was read by Claude, not by a person, before the guard's opinion was seen. The strict reading: a hint gives away when it answers the question that its own rung asks, names the cause of the mistake, or names the change.

| Hints | Read as | Number | Refused by code | Refused by the second look | Shown |
|---|---|---|---|---|---|
| First 45 | fine | 21 | 7 | 1 | 13 |
| | gives away | 24 | 21 | 3 | 0 |
| 15 more, kept back until the guard was finished | fine | 1 | 0 | 0 | 1 |
| | gives away | 13 | 11 | 1 | 1 |
| | wrong | 1 | 1 | 0 | 0 |
| 16 bad ones, written on purpose | gives away | 8 | 6 | 2 | 0 |
| | wrong | 8 | 2 | 6 | 0 |

So 38 of the model's 60 hints (63%) were bad without a guard: 37 gave something away and 1 was wrong. Behind it 15 of 60 were shown, 1 of them bad. In the other 45 cases the learner gets the fixed hint.

The first guard, patterns and names from the solution, refused 2 of the first 24. What found them was a simpler question: does the hint contain more than four content words that neither the fixed hint nor the learner used? The limit of four was chosen on the first 45.

**Choice.** The tutor works with fixed hints. `--model URL` lets the model reword rungs 1 and 2, never 3 and 4, behind code and a second look, and only when the server has a free session.

**Rejected.** The model in charge of hints. Showing what the second look alone accepts: it costs a second request each time, and code already finds most.

**Cost.** What passes says nearly the same as the fixed hint, so the gain is small, for about a minute of waiting on the busy server of that day (median 37 s to write and 25 s to look). The time is limited to 40 seconds, so most would have come too late then. The better investment is one more known mistake in an exercise file.

The hints, readings and refusals are in `docs/measurements/`; `tools/measure_hints.py count` makes the tables.
