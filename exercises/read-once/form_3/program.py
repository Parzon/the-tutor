banned = "b"
letters = "abc"
allowed = (letter for letter in letters if letter != banned)
letters = "xyz"
banned = "a"
print("".join(allowed) + "|" + "".join(allowed))
