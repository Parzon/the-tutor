import os
from pathlib import Path


def save(path, parts):
    other = str(path) + ".new"
    with open(other, "w") as file:
        for part in parts:
            file.write(part)
        file.flush()
        os.fsync(file.fileno())
    os.replace(other, path)
