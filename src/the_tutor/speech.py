"""Understands what a learner says in a spoken review: a command, an answer, how sure they are. Fixed patterns only."""

import re

UNITS = ("one", "two", "three", "four", "five", "six", "seven", "eight", "nine")
TEENS = (
    "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen", "sixteen", "seventeen", "eighteen", "nineteen",
)  # fmt: skip
TENS = ("twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety")
WORDS = {
    "zero": 0,
    **{word: n for n, word in enumerate(UNITS, start=1)},
    **{word: n for n, word in enumerate(TEENS, start=10)},
    **{word: n * 10 for n, word in enumerate(TENS, start=2)},
    **{f"{ten} {unit}": n * 10 + u for n, ten in enumerate(TENS, 2) for u, unit in enumerate(UNITS, 1)},
    **dict.fromkeys(("hundred", "a hundred", "one hundred"), 100),
    "fifty fifty": 50,
}
_UNIT = "|".join(UNITS)
NUMBER = rf"(?:\d{{1,3}}|(?:a |one )?hundred|fifty[- ]fifty|(?:{'|'.join(TENS)})(?:[- ](?:{_UNIT}))?|{'|'.join(TEENS)}|zero|{_UNIT})"
PERCENT = r"(?: ?%| ?percent| per cent)?"
SURE = r"(?:sure|certain|confident|confidence)"
IN_WORDS = (  # the first that fits counts; the number is said back to the learner
    (
        r"\b(?:not|n't|isn't) (?:\w+ )?(?:sure|certain)\b|\b(?:just |only |pure )?(?:a )?guess(?:ing)?\b|\bno idea\b",
        20,
    ),
    (
        r"\b(?:absolutely|completely|totally|very|quite|really|one hundred percent) (?:sure|certain|confident)\b",
        95,
    ),
    (r"\b(?:pretty|fairly|rather|reasonably|mostly) (?:sure|certain|confident)\b", 75),
    (r"\bi(?:'m| am) (?:sure|certain|confident)\b", 90),
)
FILLERS = frozenset(
    [
        "i'm",
        "i",
        "im",
        "am",
        "i'd",
        "say",
        "and",
        "about",
        "with",
        "it",
        "is",
        "that",
        "of",
        "the",
        "my",
        "so",
        "um",
        "uh",
        "well",
        "maybe",
        "think",
        "roughly",
        "around",
    ]
)
ADDRESS = r"^(?:hey |ask |tell |let )?(?:the |my )?tutor (?:to )?(?=\w)"
POLITE = r"(?:please |can you |could you |okay |ok |so )*"
COMMANDS = {
    "hint": rf"{POLITE}(?:give me |i need |i want )?(?:a |an |the |one |another |next )*(?:hint|clue)(?: please)?",
    "skip": rf"{POLITE}(?:skip|pass|next question|put it away)(?: (?:it|this|this one|this question|that|that one))?(?: please)?",
    "repeat": rf"{POLITE}(?:repeat|again|yes|try again|yes,? (?:try )?again|say (?:it|that) again|what was the question|repeat (?:it|that|the question))(?: please)?",
    "stop": rf"{POLITE}(?:stop|enough|that's enough|that's all|i'm done|quit|enough for (?:today|now)|stop the (?:review|quiz))(?: please)?",
    "count": rf"{POLITE}(?:count (?:it|that)|that(?:'s| is) my (?:final )?answer|final answer)(?: please| anyway)?",
    "due": r".*\b(?:due|to review|waiting for me)\b.*",
    "begin": rf"{POLITE}(?:quiz|test|ask|tutor) me.*|.*\b(?:start|begin|do|continue)\b.*\b(?:review|reviews|quiz|questions?|tutor)\b.*|(?:next|the )?(?:review|quiz|tutor)",
}
DOES_NOT_KNOW = (
    r"(?:well |sorry )?(?:i )?(?:do not|don't) know(?: that| this| it)?|(?:i have )?no idea|no clue"
)


def tidy(text: str) -> str:
    """Lower case, plain apostrophes, no closing marks."""
    return " ".join(text.replace("’", "'").lower().split()).strip(" .!?,")


def command(text: str) -> str | None:
    """The command that is the whole of what was said, or None."""
    said = tidy(text)
    said = re.sub(ADDRESS, "", said.replace(",", ""))
    return next((name for name, pattern in COMMANDS.items() if re.fullmatch(pattern, said)), None)


def does_not_know(text: str) -> bool:
    """Whether the learner only says that they do not know."""
    return re.fullmatch(DOES_NOT_KNOW, tidy(text)) is not None


def number(text: str) -> int | None:
    """A number from 0 to 100 in digits or words, or None."""
    said = tidy(text).replace("-", " ")
    if said.isdigit():
        return int(said) if int(said) <= 100 else None
    return WORDS.get(said)


def sureness(text: str, *, was_asked: bool = False) -> tuple[int | None, str]:
    """How sure the learner says they are, in percent, and the rest of what they said ("" when that was all).

    A number alone counts only when `was_asked` for it: "thirty-six percent" may be the answer.
    """
    said = tidy(text)
    if was_asked and (
        alone := re.fullmatch(rf"(?:about |maybe |i'd say |i would say |around )*({NUMBER}){PERCENT}", said)
    ):
        return number(alone.group(1)), ""
    for pattern in (
        rf"\b(?P<n>{NUMBER}){PERCENT} {SURE}\b",
        rf"\b{SURE}[^.,;\d]{{0,12}}?\b(?P<n>{NUMBER})\b{PERCENT}",
        r"(?P<n>fifty[- ]fifty)",
    ):
        if found := re.search(pattern, said):
            return number(found.group("n")), _rest(said, found)
    for pattern, percent in IN_WORDS:
        if found := re.search(pattern, said):
            return percent, _rest(said, found)
    return None, said


def _rest(said: str, found: re.Match[str]) -> str:
    rest = f"{said[: found.start()]} {said[found.end() :]}"
    words = [word for word in re.findall(r"[\w']+", rest) if word not in FILLERS]
    clean = re.sub(r"[ .,;]*(?:\b(?:and|but|i'm|i am|i'd say|with)[ .,;]*)+$", "", " ".join(rest.split()))
    return clean.strip(" .,;:") if words else ""
