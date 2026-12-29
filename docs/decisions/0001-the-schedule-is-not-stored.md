# 1. The schedule is calculated, not stored

Date: 2026-12-29

**Situation.** Every spaced repetition program keeps a card with a due date for each item. After a crash between "answer saved" and "card saved" the two disagree.

**Choice.** Only what the learner did is stored. FSRS-6 runs over all finished exercises each time. That takes milliseconds for years of use. The library is `fsrs` 6.3.5 (MIT, pure Python, maintained by the authors of FSRS), with its default weights, 90% wanted recall, no steps of minutes and no random spread.

**Rejected.** A table of cards. Our own copy of the formulas: they are in the tests instead, where they check the library on 20 histories.

**Cost.** A change of the grading rules does not change grades already given; they are stored with each exercise. A later FSRS version moves all due dates at once.
