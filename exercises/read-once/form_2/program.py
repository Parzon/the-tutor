factor = 10
words = ["a", "bb"]
sizes = (len(word) * factor for word in words)
words = ["cccc"]
factor = 1
print(sum(sizes), sum(sizes))
