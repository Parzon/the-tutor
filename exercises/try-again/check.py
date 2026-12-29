from exercise import Temporary, call


def failing(times, error=Temporary):
    calls = []

    def work():
        calls.append(1)
        if len(calls) <= times:
            raise error(f"failure {len(calls)}")
        return "done"

    return work, calls


def check_other_errors_at_once():
    work, calls = failing(5, ValueError)
    try:
        call(work, 3, lambda s: None)
    except ValueError:
        pass
    else:
        raise AssertionError("the ValueError did not reach the caller")
    assert len(calls) == 1, f"a ValueError was tried {len(calls)} times"


def check_succeeds_after_failures():
    waits = []
    work, calls = failing(3)
    assert call(work, 5, waits.append) == "done"
    assert waits == [1, 2, 4], f"expected waits [1, 2, 4], got {waits}"


def check_no_wait_after_the_last():
    waits = []
    work, calls = failing(9)
    try:
        call(work, 3, waits.append)
    except Temporary as error:
        assert str(error) == "failure 3", f"expected the last error, got {error}"
    else:
        raise AssertionError("the last error did not reach the caller")
    assert len(calls) == 3, f"3 tries were allowed, {len(calls)} were made"
    assert waits == [1, 2], f"expected waits [1, 2], got {waits}"
