tags = [lambda: letter for letter in "xyz"]
print([tag() for tag in tags], [tag() for tag in (lambda: letter for letter in "xyz")])
