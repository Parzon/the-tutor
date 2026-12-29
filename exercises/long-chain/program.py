works, steps = 0.95, 20
with_retry = 1 - (1 - works) ** 2
print(f"{works**steps:.2f} {with_retry**steps:.2f}")
