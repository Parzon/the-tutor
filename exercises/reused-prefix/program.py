RULES = "You are a patient tutor. Never give answers".split()[:7]


def reused(before, after):
    count = 0
    while count < min(len(before), len(after)) and before[count] == after[count]:
        count += 1
    return count


clock_first = reused(["09:00", *RULES], ["09:01", *RULES])
clock_last = reused([*RULES, "09:00"], [*RULES, "09:01"])
print(clock_first, clock_last)
