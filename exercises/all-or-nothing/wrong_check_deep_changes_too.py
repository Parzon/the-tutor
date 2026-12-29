from contextlib import contextmanager


@contextmanager
def changes(book):
    before = dict(book)
    try:
        yield
    except BaseException:
        book.clear()
        book.update(before)
        raise
