from exercise import merge_step


def same(tokens, expected):
    got = merge_step(list(tokens))
    assert got == expected, f"{list(tokens)} became {got}, expected {expected}"


def check_joins_the_most_frequent():
    same("babac", ["ba", "ba", "c"])


def check_a_token_is_used_once():
    same("aaa", ["aa", "a"])
    same("aaaa", ["aa", "aa"])


def check_the_first_among_equals():
    same("zyab", ["zy", "a", "b"])


def check_works_on_joined_tokens():
    same(["ab", "c", "ab", "c", "a"], ["abc", "abc", "a"])


def check_too_short():
    same("a", ["a"])
    same("", [])
