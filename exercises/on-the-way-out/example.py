def label():
    parts = {"a": 0}
    try:
        return parts
    finally:
        parts["b"] = 0
        parts = {}


print(sorted(label()))
# prints: ['a', 'b']
