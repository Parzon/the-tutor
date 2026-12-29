import os
from pathlib import Path


def store(chunks, path):
    aside = Path(path).with_suffix(".part")
    try:
        with open(aside, "wb") as file:
            size = sum(file.write(chunk) for chunk in chunks)
            file.flush()
            os.fsync(file.fileno())
        os.replace(aside, path)
    finally:
        aside.unlink(missing_ok=True)
    return size
