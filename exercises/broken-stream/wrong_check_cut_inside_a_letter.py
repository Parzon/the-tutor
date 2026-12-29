import json


def texts(chunks):
    waiting = ""
    for chunk in chunks:
        waiting += chunk.decode()
        while "\n" in waiting:
            line, waiting = waiting.split("\n", 1)
            if line == "data: [DONE]":
                return
            if line.startswith("data: "):
                yield json.loads(line[6:])["t"]
