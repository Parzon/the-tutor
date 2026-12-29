RULES = "Answer in French".split()
DOCUMENT = "The report has pages".split()


def reused(before, after):
    count = 0
    while count < min(len(before), len(after)) and before[count] == after[count]:
        count += 1
    return count


between = reused([*RULES, "Monday", *DOCUMENT], [*RULES, "Tuesday", *DOCUMENT])
at_the_end = reused([*RULES, *DOCUMENT, "Monday"], [*RULES, *DOCUMENT, "Tuesday"])
print(between, at_the_end)
