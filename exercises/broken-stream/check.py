import json

from exercise import texts


def line(text):
    return f"data: {json.dumps({'t': text}, ensure_ascii=False)}\n\n".encode()


END = b"data: [DONE]\n\n"


def same(chunks, expected):
    got = list(texts(chunks))
    assert got == expected, f"expected {expected}, got {got}"


def check_one_line_each():
    same([line("Hi"), line(" you"), END], ["Hi", " you"])


def check_several_in_one_chunk():
    same([line("a") + line("b") + END], ["a", "b"])


def check_cut_inside_a_line():
    whole = line("Hello") + line("you") + END
    for size in (1, 5, 17):
        same([whole[i : i + size] for i in range(0, len(whole), size)], ["Hello", "you"])


def check_cut_inside_a_letter():
    whole = line("é") + END
    cut = whole.index("é".encode()) + 1
    same([whole[:cut], whole[cut:]], ["é"])


def check_other_lines_are_ignored():
    same([b": keep-alive\n\nevent: x\n", line("a"), END], ["a"])


def check_nothing_after_done():
    def chunks():
        yield line("a") + END
        raise RuntimeError("the stream was read after [DONE]")

    same(chunks(), ["a"])


def check_as_soon_as_possible():
    taken = []

    def chunks():
        for part in (line("a"), line("b"), END):
            taken.append(1)
            yield part

    first = next(texts(chunks()))
    assert (first, len(taken)) == ("a", 1), f"{len(taken)} chunks were read before the first text came out"
