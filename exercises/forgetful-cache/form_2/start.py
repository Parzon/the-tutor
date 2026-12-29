class Shelf:
    def __init__(self, clock, room, lifetime):
        self.things = {}

    def store(self, key, value):
        self.things[key] = value

    def fetch(self, key):
        return self.things[key]
