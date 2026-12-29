from exercise import Temporary, patient


def call(work, tries, sleep):
    return patient(work, [2**number for number in range(tries - 1)], sleep)
