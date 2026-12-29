import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest

from the_tutor.model import LocalModel
from the_tutor.rules import Try
from the_tutor.wording import ModelError, word_hint

GOOD = "You expect each function to keep a value. What does it look up when it is called?"
FINE = '{"gives_away": false, "wrong": false, "reason": "ok"}'
TRY = Try(
    1, "[2, 2, 2] [2, 2, 2]", 90, "same code", False, "That is not what it prints.", "[2, 2, 2] [0, 1, 2]"
)


def replies(*texts):
    asked = []

    def complete(system, user):
        asked.append((system, user))
        return texts[len(asked) - 1]

    return complete, asked


def test_a_hint_that_both_looks_accept(catalogue):
    complete, asked = replies(GOOD, FINE)
    worded = word_hint(catalogue["late-names"], TRY, "the fixed hint", complete)
    assert (worded.text, worded.objections) == (GOOD, ())
    assert "[0, 1, 2]" not in asked[0][1]  # the writer never sees the answer
    assert "[0, 1, 2]" in asked[1][1]


def test_what_code_refuses_is_not_asked_about_again(catalogue):
    complete, asked = replies("It prints [2, 2, 2] [0, 1, 2].")
    assert word_hint(catalogue["late-names"], TRY, "fixed", complete).objections
    assert len(asked) == 1


@pytest.mark.parametrize(
    "second",
    [
        '{"gives_away": true, "wrong": false, "reason": "too clear"}',
        'Well: {"gives_away": false, "wrong": true, "reason": "false"}',
        "I think it is fine.",
        "{broken}",
        '{"gives_away": "no", "wrong": false}',
        "[]",
    ],
)
def test_any_doubt_of_the_second_look_counts(catalogue, second):
    complete, _ = replies(GOOD, second)
    assert word_hint(catalogue["late-names"], TRY, "fixed", complete).objections


@pytest.fixture
def server():
    behaviour = {}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            slots = [{"is_processing": busy} for busy in behaviour.get("slots", [])]
            models = {"data": [{"id": "some-model"}]}
            self.wfile.write(json.dumps(models if self.path == "/v1/models" else slots).encode())

        def do_POST(self):
            self.rfile.read(int(self.headers["Content-Length"]))
            time.sleep(behaviour.get("wait", 0))
            self.send_response(behaviour.get("status", 200))
            self.end_headers()
            self.wfile.write(behaviour["body"].encode())

        def log_message(self, *_):
            pass

    http = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    http.handle_error = lambda *_: None  # a client that did not wait is part of the test
    threading.Thread(target=http.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{http.server_port}", behaviour
    http.shutdown()


def answer(text, reason="stop"):
    return json.dumps({"choices": [{"message": {"content": text}, "finish_reason": reason}]})


def test_a_reply(server):
    url, behaviour = server
    behaviour.update(body=answer("hello"), slots=[True, False])
    model = LocalModel(url, seconds=5)
    assert model.is_free()
    behaviour["slots"] = [True, True]
    assert not model.is_free()
    assert model.loaded() == "some-model"
    assert model.complete("s", "u") == "hello"


@pytest.mark.parametrize(
    "bad",
    [
        {"body": answer("half", "length")},
        {"body": answer("")},
        {"body": "no json"},
        {"body": "{}"},
        {"body": "[]"},
        {"body": "x", "status": 503},
        {"body": answer("late"), "wait": 0.5},
    ],
)
def test_no_usable_reply_is_a_model_error(server, bad):
    url, behaviour = server
    behaviour.update(bad)
    with pytest.raises(ModelError):
        LocalModel(url, seconds=0.3).complete("s", "u")


def test_nobody_there():
    model = LocalModel("http://127.0.0.1:9", seconds=1)
    assert not model.is_free()
    with pytest.raises(ModelError):
        model.complete("s", "u")
