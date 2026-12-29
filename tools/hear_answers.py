"""Say each sample answer with a machine voice, hear it again, and see whether the tutor still understands it.

python tools/hear_answers.py http://127.0.0.1:9961        (cpu-voice serve)
"""

import json
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parents[1] / "tests"))
sys.path.insert(0, str(Path(__file__).parents[1] / "src"))

from test_agent import SAID, SPOKEN
from test_forms import TURNED

from the_tutor import speech
from the_tutor.judge import told

SURE = (
    ("I'm eighty percent sure", 80),
    ("ninety-five percent sure", 95),
    ("I'm not sure", 20),
    ("I'm pretty sure", 75),
)


def post(url: str, body: bytes, kind: str) -> bytes:
    """One request to the speech service."""
    request = urllib.request.Request(url, data=body, headers={"Content-Type": kind})
    with urllib.request.urlopen(request, timeout=60) as reply:
        return bytes(reply.read())


def main() -> int:
    """Speak, transcribe, judge; print what was lost on the way."""
    service, right, number = sys.argv[1], 0, 0
    asked = [(SPOKEN[name], ways) for name, ways in SAID.items()]
    asked += [(SPOKEN[name].form(2), ways) for name, ways in TURNED.items()]
    for question, ways in asked:
        for words, expected in zip(ways, (True, False), strict=True):
            said, percent = SURE[number % len(SURE)]
            number += 1
            whole = f"{words.rstrip('.')}, {said}."
            sound = post(f"{service}/speak", json.dumps({"text": whole}).encode(), "application/json")
            heard = json.loads(post(f"{service}/transcribe", sound, "audio/wav"))["text"]
            sure, rest = speech.sureness(heard)
            if (told(question, rest), sure) == (expected, percent):
                right += 1
            else:
                sys.stdout.write(
                    f"{question.name}: said {whole!r}, heard {heard!r}, understood {sure}, {rest!r}\n"
                )
    sys.stdout.write(f"{right} of {number} understood\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
