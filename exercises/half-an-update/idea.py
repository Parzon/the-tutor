"""The inner object is changed first, then the assignment into the tuple fails: an error, and the change stays."""

FORMS = [
    {"before": [1], "more": [2], "show": lambda failed, inner: f"{'refused' if failed else 'fine'} {(inner,)}"},
    {"before": [5], "more": [6, 7], "show": lambda failed, inner: f"{'error' if failed else 'done'} {('a', inner)}"},
    {"before": [1], "more": [2], "show": lambda failed, inner: f"{len(inner)} {failed}"},
]


def right(before, more, show):
    return show(True, before + more)


def an_error_undoes_everything(before, more, show):
    return show(True, before)


def the_tuple_does_not_matter(before, more, show):
    return show(False, before + more)


WRONG = [an_error_undoes_everything, the_tuple_does_not_matter]
