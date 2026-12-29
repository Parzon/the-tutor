"""super() goes to the next class in the order of the object: itself, its parents as listed, the shared parent last."""

FORMS = [
    {"own": "Child", "parents": ["Left", "Right"], "shared": "Base"},
    {"own": "Player", "parents": ["Video", "Audio"], "shared": "Engine"},
    {"own": "All", "parents": ["C", "A", "B"], "shared": "Root"},
]


def right(own, parents, shared):
    return " ".join([own, *parents, shared])


def super_is_the_parent(own, parents, shared):
    return " ".join([own, parents[0], shared])


def branch_after_branch(own, parents, shared):
    return " ".join([own, *(f"{parent} {shared}" for parent in parents)])


WRONG = [super_is_the_parent, branch_after_branch]
