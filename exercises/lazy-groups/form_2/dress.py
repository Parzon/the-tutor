def pages(rows, most):
    yield from enumerate(groups(rows, most), start=1)
