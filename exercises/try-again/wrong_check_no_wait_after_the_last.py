class Temporary(Exception):
    pass


def call(work, tries, sleep):
    for number in range(tries):
        try:
            return work()
        except Temporary as error:
            last = error
            sleep(2**number)
    raise last
