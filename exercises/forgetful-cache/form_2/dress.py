class Shelf:
    def __init__(self, clock, room, lifetime):
        self.cache = Cache(room, lifetime, clock)
        self.store = self.cache.put

    def fetch(self, key):
        value = self.cache.get(key)
        if value is None:
            raise KeyError(key)
        return value
