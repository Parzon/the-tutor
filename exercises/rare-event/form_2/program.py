leaks, clean = 100, 99_900
real_reports = leaks * 99 // 100
false_reports = clean * 1 // 100
print(f"{real_reports / (real_reports + false_reports):.2f}")
