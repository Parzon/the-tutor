"""Asks the local language model over HTTP. One question, one reply, no retry: the caller has a fixed hint ready."""

import json
import time
import urllib.error
import urllib.request

from the_tutor.wording import ModelError

HEALTH_SECONDS = 3.0
MOST_TOKENS = 1500


class LocalModel:
    """An OpenAI-style endpoint. All questions of one instance together get `seconds`, so a busy model cannot stall."""

    def __init__(self, url: str, *, seconds: float) -> None:
        self._url = url.rstrip("/")
        self._deadline = time.monotonic() + seconds

    def is_free(self) -> bool:
        """Whether the server is up and has a free session. It is shared, and a learner should not wait in line."""
        try:
            with urllib.request.urlopen(f"{self._url}/slots", timeout=HEALTH_SECONDS) as reply:
                return any(not slot["is_processing"] for slot in json.load(reply))
        except (OSError, ValueError, LookupError, TypeError):
            return False

    def loaded(self) -> str:
        """The name of the model the server has loaded now. Raises ModelError."""
        try:
            with urllib.request.urlopen(f"{self._url}/v1/models", timeout=HEALTH_SECONDS) as reply:
                return str(json.load(reply)["data"][0]["id"])
        except (OSError, ValueError, LookupError, TypeError) as error:
            raise ModelError(f"the server does not name its model: {error}") from error

    def complete(self, system: str, user: str) -> str:
        """The reply to one question. Raises ModelError for no reply in time, an error, or a reply that was cut off."""
        left = self._deadline - time.monotonic()
        if left <= 0:
            raise ModelError("the model took too long")
        body = {
            "model": self.loaded(),
            "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
            "max_tokens": MOST_TOKENS,
            "temperature": 0.2,
            "reasoning_effort": "low",
        }
        request = urllib.request.Request(
            f"{self._url}/v1/chat/completions",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=left) as reply:
                choice = json.load(reply)["choices"][0]
        except (OSError, ValueError, LookupError, TypeError) as error:
            raise ModelError(f"the model did not answer: {error}") from error
        text = (choice.get("message") or {}).get("content") or ""
        if choice.get("finish_reason") != "stop" or not text.strip():
            raise ModelError(f"the model's reply was cut off ({choice.get('finish_reason')})")
        return str(text)
