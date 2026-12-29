from exercise import store


def save(path, parts):
    sizes = []

    def chunks():
        for part in parts:
            sizes.append(len(part.encode()))
            yield part.encode()

    got = store(chunks(), path)
    assert got == sum(sizes), f"{sum(sizes)} bytes were stored, it returned {got}"
