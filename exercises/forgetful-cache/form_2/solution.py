class Shelf:
    def __init__(self, clock, room, lifetime):
        self.clock, self.room, self.lifetime = clock, room, lifetime
        self.things = {}  # the one used longest ago comes first

    def store(self, key, value):
        self.things.pop(key, None)
        self.things[key] = (value, self.clock())
        if len(self.things) > self.room:
            del self.things[next(iter(self.things))]

    def fetch(self, key):
        value, stored = self.things.pop(key)
        if self.clock() - stored > self.lifetime:
            raise KeyError(key)
        self.things[key] = (value, stored)
        return value
