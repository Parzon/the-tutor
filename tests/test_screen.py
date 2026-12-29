from the_tutor.screen import fit


def test_prose_is_broken_between_words_and_code_and_paths_are_not():
    path = "/a/very/long-path/that-must-stay/in-one/piece-0002-calm-softmax.py"
    text = f"some words before {path}\n    code = 'an indented line stays as it is, however long'"
    assert fit(text, 40).splitlines() == [
        "some words before",
        path,
        "    code = 'an indented line stays as it is, however long'",
    ]
