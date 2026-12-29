class Temporary(Exception):
    pass


def patient(work, waits, sleep):
    return work()
