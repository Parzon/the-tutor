RULES = "Never give the answer".split()


def new_work(before, after):
    same = 0
    while same < len(after) and before[same] == after[same]:
        same += 1
    return len(after) - same


print(new_work(["09:00", *RULES], ["09:01", *RULES]), new_work([*RULES, "09:00"], [*RULES, "09:01"]))
