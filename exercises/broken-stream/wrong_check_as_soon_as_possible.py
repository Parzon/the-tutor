import json


def texts(chunks):
    whole = b""
    for chunk in chunks:
        whole += chunk
        if b"data: [DONE]\n" in whole:
            break
    for line in whole.splitlines():
        if line == b"data: [DONE]":
            return
        if line.startswith(b"data: "):
            yield json.loads(line[6:])["t"]
