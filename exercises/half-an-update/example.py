class Loud(dict):
    def __setitem__(self, key, value):
        raise TypeError("no assignment here")


shelf = Loud(books=["A"])
try:
    shelf["books"] += ["B"]
except TypeError:
    print(len(shelf["books"]))
# prints: 2
