from pathlib import Path


def save(path, parts):
    file = open(path, "w")
    try:
        file.writelines(parts)
    finally:
        file.close()
