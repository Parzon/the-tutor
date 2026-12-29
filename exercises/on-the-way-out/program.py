def number():
    x = 1
    try:
        return x
    finally:
        x = 2


def items():
    x = [1]
    try:
        return x
    finally:
        x.append(2)


print(number(), items())
