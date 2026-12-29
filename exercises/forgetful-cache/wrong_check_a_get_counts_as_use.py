class Cache:
    def __init__(self, size, seconds, clock):
        self.size, self.seconds, self.clock = size, seconds, clock
        self.entries = {}

    def get(self, key):
        value, stored = self.entries.get(key, (None, 0))
        return value if self.clock() - stored <= self.seconds else None

    def put(self, key, value):
        self.entries.pop(key, None)
        self.entries[key] = (value, self.clock())
        if len(self.entries) > self.size:
            del self.entries[next(iter(self.entries))]
