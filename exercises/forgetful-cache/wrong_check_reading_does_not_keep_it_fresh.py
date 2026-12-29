class Cache:
    def __init__(self, size, seconds, clock):
        self.size, self.seconds, self.clock = size, seconds, clock
        self.entries = {}

    def get(self, key):
        if key not in self.entries:
            return None
        value, stored = self.entries.pop(key)
        if self.clock() - stored > self.seconds:
            return None
        self.entries[key] = (value, self.clock())
        return value

    def put(self, key, value):
        self.entries.pop(key, None)
        self.entries[key] = (value, self.clock())
        if len(self.entries) > self.size:
            del self.entries[next(iter(self.entries))]
