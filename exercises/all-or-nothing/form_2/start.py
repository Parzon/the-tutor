class Changes:
    def __init__(self, book):
        self.book = book

    def __enter__(self):
        return self.book

    def __exit__(self, kind, error, trace):
        pass
