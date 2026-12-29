import json


def texts(chunks):
    waiting = b""
    for chunk in chunks:
        waiting += chunk
        while b"\n" in waiting:
            line, waiting = waiting.split(b"\n", 1)
            line = line.strip()
            if not line.startswith(b"data: "):
                continue
            data = line.removeprefix(b"data: ")
            if data == b"[DONE]":
                return
            yield json.loads(data)["t"]
