def total():
    amount = 7
    try:
        return amount
    finally:
        amount = 0


def basket():
    things = ["egg"]
    try:
        return things
    finally:
        things.clear()


print(total(), basket())
