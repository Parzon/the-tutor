class Name(str):
    def __hash__(self):
        return hash(self.lower())

    def __eq__(self, other):
        return self.lower() == other.lower()


print({Name("ANNA"): 1, Name("anna"): 2})
# prints: {'ANNA': 2}
