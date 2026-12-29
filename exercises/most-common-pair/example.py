# Shaking hands in a row: each person can greet one neighbour, going from the left.
people = ["ann", "ben", "cat", "dan", "eve"]
pairs, waiting = [], None
for person in people:
    if waiting is None:
        waiting = person
    else:
        pairs.append(f"{waiting}+{person}")
        waiting = None
print(pairs, waiting)
# prints: ['ann+ben', 'cat+dan'] eve
