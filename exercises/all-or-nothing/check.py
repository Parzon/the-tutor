from exercise import changes


def check_good_changes_stay():
    book = {"a": 1}
    with changes(book):
        book["b"] = 2
    assert book == {"a": 1, "b": 2}


def check_the_error_goes_on():
    try:
        with changes({}):
            raise KeyError("stop")
    except KeyError:
        return
    raise AssertionError("the error did not reach the caller")


def check_the_same_object():
    book = {"a": 1}
    try:
        with changes(book):
            book["a"] = 2
            book["b"] = 3
            raise KeyError("stop")
    except KeyError:
        pass
    assert book == {"a": 1}, f"after the error the caller's book is {book}"


def check_deep_changes_too():
    book = {"a": [1]}
    try:
        with changes(book):
            book["a"].append(2)
            raise KeyError("stop")
    except KeyError:
        pass
    assert book == {"a": [1]}, f"after the error the caller's book is {book}"
