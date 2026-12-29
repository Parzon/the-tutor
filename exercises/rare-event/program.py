bad, good = 100, 9900
blocked_bad = bad * 95 // 100
blocked_good = good * 5 // 100
print(f"{blocked_bad / (blocked_bad + blocked_good):.2f}")
