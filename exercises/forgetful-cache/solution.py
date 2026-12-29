from collections import OrderedDict


class Cache:
    def __init__(self, size, seconds, clock):
        self.size, self.seconds, self.clock = size, seconds, clock
        self.entries = OrderedDict()

    def get(self, key):
        if key not in self.entries:
            return None
        value, stored = self.entries[key]
        if self.clock() - stored > self.seconds:
            del self.entries[key]
            return None
        self.entries.move_to_end(key)
        return value

    def put(self, key, value):
        self.entries[key] = (value, self.clock())
        self.entries.move_to_end(key)
        if len(self.entries) > self.size:
            self.entries.popitem(last=False)
