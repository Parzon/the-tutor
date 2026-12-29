import os
from pathlib import Path


def save(path, parts):
    with open(path, "w") as file:
        for part in parts:
            file.write(part)
