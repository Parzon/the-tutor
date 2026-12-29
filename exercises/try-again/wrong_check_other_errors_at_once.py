class Temporary(Exception):
    pass


def call(work, tries, sleep):
    for number in range(tries):
        try:
            return work()
        except Exception:
            if number == tries - 1:
                raise
            sleep(2**number)
