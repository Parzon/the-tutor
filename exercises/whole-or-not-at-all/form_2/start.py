import os
from pathlib import Path


def store(chunks, path):
    with open(path, "wb") as file:
        return sum(file.write(chunk) for chunk in chunks)
