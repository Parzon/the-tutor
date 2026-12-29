from itertools import count, islice


def pages(rows, most):
    rows = iter(rows)
    for number in count(1):
        page = list(islice(rows, most))
        if not page:
            return
        yield number, page
