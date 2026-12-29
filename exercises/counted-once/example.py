# Creating a folder: do not ask whether it exists, try, and let the file system decide who was first.
import os
import tempfile

place = os.path.join(tempfile.mkdtemp(), "lock")


def take():
    try:
        os.mkdir(place)
    except FileExistsError:
        return False
    return True


print(take(), take())
# prints: True False
