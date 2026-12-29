"""One learner at work: opens an exercise, takes a try, gives a hint. It asks the rules first and the record last.

The order inside each step makes a kill harmless. A try is written down before it runs; the next start judges it. A hint
is written down before it is shown; `show` repeats it. Judging the same try again gives the same verdict.
"""

from collections.abc import Callable, Mapping
from dataclasses import dataclass, replace
from datetime import date, datetime, tzinfo

from the_tutor import ladder, rules
from the_tutor.exercises import Exercise
from the_tutor.judge import Run, judge, told
from the_tutor.record import Episode, Record, reviews
from the_tutor.rules import Hint, RefusedError, Try
from the_tutor.schedule import NEW_PER_DAY, Choice, choose, next_form
from the_tutor.wording import ModelError, Worded

Word = Callable[[Exercise, Try, str], Worded]
UNCLEAR = "I could not tell whether that is right, so it did not count. Say: count it, if you stand by it. Or can you say it in other words?"
Objected = Callable[[str, Worded], None]


@dataclass(frozen=True)
class Sitting:
    """An episode together with its exercise."""

    episode: Episode
    exercise: Exercise


class Lesson:
    """The tutor's steps, at the desk or by voice. The clock, the sandbox and the model come from outside."""

    def __init__(
        self,
        record: Record,
        catalogue: Mapping[str, Exercise],
        *,
        run: Run,
        now: Callable[[], datetime],
        zone: tzinfo,
        place: str = "desk",
        word: Word | None = None,
        objected: Objected = lambda _exercise, _worded: None,
    ) -> None:
        self.record = record
        self.catalogue = catalogue
        self.zone = zone
        self.place = place
        self._run = run
        self._now = now
        self._word = word
        self._objected = objected

    def by_voice(self) -> "Lesson":
        """The same tutor for spoken questions: its own open question, no sandbox needed, hints as they are written."""
        return Lesson(
            self.record, self.catalogue, run=self._run, now=self._now, zone=self.zone, place="voice"
        )

    def today(self) -> date:
        """The learner's calendar day."""
        return self._now().astimezone(self.zone).date()

    def current(self) -> Sitting | None:
        """The open exercise, or None. A try that a kill left without a verdict is judged first."""
        episode = self.record.open_one(self.place)
        if episode is None:
            return None
        sitting = self._sitting(episode)
        if episode.tries and episode.tries[-1].right is None:
            return self._judge_last(sitting)
        return sitting

    def next(self, *, track: str | None = None, more: bool = False) -> tuple[Sitting, Choice] | None:
        """Open what is due, or a new exercise (of `track`), or None when today is done. Raises RefusedError when one is open."""
        if self.current() is not None:
            raise RefusedError("There is an exercise open. Finish it, or put it away with: skip")
        choice = self.waiting(track=track, more=more)
        if choice is None:
            return None
        tried = sum(1 for e in self.record.episodes() if e.exercise == choice.exercise and e.tries)
        form = next_form(1 + len(self.catalogue[choice.exercise].others), tried)
        return self._sitting(self.record.open_episode(choice.exercise, self._now(), self.place, form)), choice

    def waiting(self, *, track: str | None = None, more: bool = False) -> Choice | None:
        """What `next` would open."""
        mine = {name for name, e in self.catalogue.items() if e.is_recall == (self.place == "voice")}
        history = [review for review in reviews(self.record.episodes(), self.zone) if review.exercise in mine]
        seen = {review.exercise for review in history if review.grade is not None}
        offered = [
            name for name, e in self.catalogue.items()
            if name in mine and (track in (None, e.track) or name in seen)
        ]  # fmt: skip
        return choose(offered, history, self.today(), new_per_day=len(offered) if more else NEW_PER_DAY)

    def attempt(self, answer: str, sure: int | None, why: str, *, as_it_is: bool = False) -> Sitting:
        """Take a try and judge it. Raises RefusedError when it is not one, SandboxError when it could not run.

        A spoken answer that cannot be told right or wrong is refused, or counts as wrong with `as_it_is`.
        """
        sitting = self._needed()
        exercise, tries = sitting.exercise, sitting.episode.tries
        language = "text" if exercise.is_prediction else exercise.language
        start = "" if exercise.is_prediction else exercise.start
        if exercise.is_recall and told(exercise, answer) is None and not as_it_is:
            raise RefusedError(UNCLEAR)
        rules.check_try(answer, sure, why, tries, start=start, language=language)
        attempt = Try(len(tries) + 1, answer, sure or 0, why.strip())
        self.record.add_try(sitting.episode.number, attempt, self._now())
        return self._judge_last(self._sitting(self.record.episode(sitting.episode.number)))

    def _judge_last(self, sitting: Sitting) -> Sitting:
        episode, exercise = sitting.episode, sitting.exercise
        last = episode.tries[-1]
        verdict = judge(exercise, last.answer, self._run)
        judged = replace(
            last, right=verdict.right, output=verdict.output, actual=verdict.actual, failed=verdict.failed
        )
        worth = rules.grade((*episode.tries[:-1], judged), episode.hints, is_code=exercise.kind == "write")
        self.record.judge_try(episode.number, judged, self._now(), grade=worth)
        return self._sitting(self.record.episode(episode.number))

    def hint(self) -> Sitting:
        """Give the next rung. Raises RefusedError before a try, twice for one try, or when it is solved."""
        sitting = self._needed()
        episode, exercise = sitting.episode, sitting.exercise
        number = rules.next_rung(episode.tries, episode.hints)
        last = episode.tries[-1]
        mistake = ladder.known_mistake(exercise, last)
        rung = ladder.rung(exercise, number, last, mistake)
        words, worded_by = rung.words, "file"
        if rung.may_be_reworded and self._word is not None:
            better = self._reworded(exercise, last, rung.words)
            if better:
                words, worded_by = better, "model"
        text = f"{words}\n{rung.attached}".strip()
        worth = rules.AGAIN if number == rules.ANSWER_RUNG else None
        self.record.add_hint(
            episode.number, Hint(number, last.number, text, worded_by), self._now(), grade=worth
        )
        return self._sitting(self.record.episode(episode.number))

    def _reworded(self, exercise: Exercise, last: Try, fixed: str) -> str:
        """The model's words when nothing speaks against them, else ""."""
        assert self._word is not None
        try:
            worded = self._word(exercise, last, fixed)
        except ModelError:
            return ""
        if worded.objections:
            self._objected(exercise.name, worded)
            return ""
        return worded.text

    def skip(self) -> Episode:
        """Put the open exercise away. After a wrong try that counts as not known; before any try it counts as nothing."""
        episode = self.record.open_one(self.place)
        if episode is None:
            raise RefusedError("No exercise is open.")
        exercise = self.catalogue.get(episode.exercise)  # may be gone, and then this is the only way out
        is_code = exercise is not None and exercise.kind == "write"
        worth = rules.grade(episode.tries, episode.hints, is_code=is_code)
        self.record.put_away(episode.number, self._now(), grade=worth)
        return self.record.episode(episode.number)

    def _needed(self) -> Sitting:
        sitting = self.current()
        if sitting is None:
            raise RefusedError("No exercise is open. Begin with: next")
        return sitting

    def _sitting(self, episode: Episode) -> Sitting:
        exercise = self.catalogue.get(episode.exercise)
        if exercise is None:
            raise RefusedError(
                f"The exercise {episode.exercise} is no longer there. Bring its folder back, or: skip"
            )
        return Sitting(episode, exercise.form(episode.form))
