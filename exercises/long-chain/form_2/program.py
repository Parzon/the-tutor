works, steps = 0.9, 10
run, run_with_retry = 1.0, 1.0
for step in range(steps):
    run *= works
    run_with_retry *= 1 - (1 - works) ** 2
print(f"{run:.2f} {run_with_retry:.2f}")
