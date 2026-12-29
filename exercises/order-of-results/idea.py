"""gather returns results in the order of its arguments; what the tasks write down themselves is in finishing order."""

FORMS = [
    {"tasks": [("slow", 0.2), ("fast", 0.05)], "show": lambda results, finished: f"{results} {finished}"},
    {"tasks": [(1, 0.15), (2, 0.25), (3, 0.05)], "show": lambda results, finished: f"{finished} {results}"},
    {
        "tasks": [("a", 0.25), ("b", 0.05), ("c", 0.15)],
        "show": lambda results, finished: f"{results.index('b')} {finished.index('b')}",
    },
]


def _passed(tasks):
    return [name for name, _ in tasks]


def _finished(tasks):
    return [name for name, _ in sorted(tasks, key=lambda task: task[1])]


def right(tasks, show):
    return show(_passed(tasks), _finished(tasks))


def gather_returns_as_they_finish(tasks, show):
    return show(_finished(tasks), _finished(tasks))


def one_after_the_other(tasks, show):
    return show(_passed(tasks), _passed(tasks))


WRONG = [gather_returns_as_they_finish, one_after_the_other]
