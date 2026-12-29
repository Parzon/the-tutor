import copy
from contextlib import contextmanager


@contextmanager
def changes(book):
    before = copy.deepcopy(book)
    try:
        yield
    except Exception:
        book.clear()
        book.update(before)
