import copy
from contextlib import contextmanager


@contextmanager
def changes(book):
    before = copy.deepcopy(book)
    try:
        yield
    except BaseException:
        book.clear()
        book.update(before)
        raise
