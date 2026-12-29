import os
from pathlib import Path


def save(path, parts):
    temporary = Path(path).with_name(f".{Path(path).name}.new")
    try:
        with open(temporary, "w") as file:
            for part in parts:
                file.write(part)
            file.flush()
            os.fsync(file.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)
