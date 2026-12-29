# Going back to the old folder, whatever happens inside the block
import os
from contextlib import contextmanager


@contextmanager
def inside(folder):
    before = os.getcwd()
    os.chdir(folder)
    try:
        yield
    finally:
        os.chdir(before)


start = os.getcwd()
try:
    with inside("/"):
        raise ValueError
except ValueError:
    print(os.getcwd() == start)
# prints: True
