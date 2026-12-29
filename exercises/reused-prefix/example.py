before = "system rules | question A | document".split(" | ")
after = "system rules | question B | document".split(" | ")
count = 0
while before[count] == after[count]:
    count += 1
print(count, "of", len(after))  # the document is the same and still has to be read again
# prints: 1 of 3
