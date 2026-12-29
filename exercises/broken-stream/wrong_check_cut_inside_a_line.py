import json


def texts(chunks):
    for chunk in chunks:
        for line in chunk.splitlines():
            if line == b"data: [DONE]":
                return
            if line.startswith(b"data: "):
                yield json.loads(line[6:])["t"]
