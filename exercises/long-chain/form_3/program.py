works, steps = 0.99, 100
with_retry = 1 - (1 - works) ** 2
print(f"{1 - works**steps:.2f} {1 - with_retry**steps:.2f}")
