class Temporary(Exception):
    pass


def call(work, tries, sleep):
    return work()
