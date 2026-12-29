# A running average: the value at position i uses positions 0 to i, and is divided by how many there are.
temperatures = [10.0, 20.0, 60.0]
running = []
for i in range(len(temperatures)):
    seen = temperatures[: i + 1]
    running.append(sum(seen) / len(seen))
print(running)
# prints: [10.0, 15.0, 30.0]
