def first():
    x = {"n": 1}
    try:
        return x
    finally:
        x["n"] = 5


def second():
    x = {"n": 1}
    try:
        return x
    finally:
        x = {"n": 5}


print(first()["n"], second()["n"])
