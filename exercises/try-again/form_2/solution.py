class Temporary(Exception):
    pass


def patient(work, waits, sleep):
    for seconds in waits:
        try:
            return work()
        except Temporary:
            sleep(seconds)
    return work()
