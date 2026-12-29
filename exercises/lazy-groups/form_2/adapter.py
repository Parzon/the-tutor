from exercise import pages


def groups(stream, size):
    for expected, (number, page) in enumerate(pages(stream, size), start=1):
        assert number == expected, f"page {expected} came with the number {number}"
        yield page
