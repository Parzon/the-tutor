import copy


class Changes:
    def __init__(self, book):
        self.book = book

    def __enter__(self):
        self.before = copy.deepcopy(self.book)
        return self.book

    def __exit__(self, kind, error, trace):
        if kind is not None:
            self.book.clear()
            self.book.update(self.before)
