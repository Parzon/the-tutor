# The last three visitors, each once, the latest at the end: an existing name is taken out and put in again.
visitors = {}
for name in ["ada", "bob", "cy", "ada", "dee"]:
    visitors.pop(name, None)
    visitors[name] = True
    if len(visitors) > 3:
        del visitors[next(iter(visitors))]
print(list(visitors))
# prints: ['cy', 'ada', 'dee']
