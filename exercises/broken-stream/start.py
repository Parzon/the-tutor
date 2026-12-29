import json


def texts(chunks):
    for chunk in chunks:
        line = chunk.decode()
        yield json.loads(line.removeprefix("data: "))["t"]
