from exercise import Shelf


class Cache:
    def __init__(self, size, seconds, clock):
        self.shelf = Shelf(clock, size, seconds)
        self.put = self.shelf.store

    def get(self, key):
        try:
            value = self.shelf.fetch(key)
        except KeyError:
            return None
        assert value is not None, "fetch gave None for something that is not there"
        return value
