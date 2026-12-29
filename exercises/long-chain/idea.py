"""A chain works when every step does, so the shares multiply; a step with a retry fails only when both tries do."""

FORMS = [
    {"fails": 0.05, "steps": 20, "ask": lambda works: f"{works:.2f}"},
    {"fails": 0.1, "steps": 10, "ask": lambda works: f"{works:.2f}"},
    {"fails": 0.01, "steps": 100, "ask": lambda works: f"{1 - works:.2f}"},
]


def _chain(fails, steps):
    share = 1.0
    for _ in range(steps):
        share *= 1 - fails
    return share


def right(fails, steps, ask):
    return f"{ask(_chain(fails, steps))} {ask(_chain(fails * fails, steps))}"


def as_good_as_a_step(fails, steps, ask):
    return f"{ask(1 - fails)} {ask(1 - fails * fails)}"


def a_second_try_doubles_the_run(fails, steps, ask):
    return f"{ask(_chain(fails, steps))} {ask(2 * _chain(fails, steps))}"


WRONG = [as_good_as_a_step, a_second_try_doubles_the_run]
