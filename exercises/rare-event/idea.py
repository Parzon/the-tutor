"""Count both groups: the many good ones give more false alarms than the few bad ones give hits."""

FORMS = [
    {"bad": 100, "good": 9900, "hit": 0.95, "ask": lambda hits, alarms: f"{hits / (hits + alarms):.2f}"},
    {"bad": 100, "good": 99900, "hit": 0.99, "ask": lambda hits, alarms: f"{hits / (hits + alarms):.2f}"},
    {"bad": 500, "good": 9500, "hit": 0.90, "ask": lambda hits, alarms: f"{alarms / hits:.1f}"},
]


def right(bad, good, hit, ask):
    return ask(bad * hit, good * (1 - hit))


def the_rates_are_the_answer(bad, good, hit, ask):
    return ask(hit, 1 - hit)


def both_groups_are_equal(bad, good, hit, ask):
    return ask(1, 1)


WRONG = [the_rates_are_the_answer, both_groups_are_equal]
