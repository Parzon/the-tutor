class Changes:
    def __init__(self, book):
        self.inner = changes(book)

    def __enter__(self):
        return self.inner.__enter__()

    def __exit__(self, *error):
        return self.inner.__exit__(*error)
