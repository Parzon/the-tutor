# Topping up two glasses to a wanted level: only the glass that is short gets something, and exactly what it lacks.
wanted, have = [5, 3, 4], [6, 1, 3]
lacking = [max(w - h, 0) for w, h in zip(wanted, have)]
print([part / sum(lacking) for part in lacking])
# prints: [0.0, 0.6666666666666666, 0.3333333333333333]
