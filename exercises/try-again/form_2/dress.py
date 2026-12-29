def patient(work, waits, sleep):
    left = iter([*waits, "one wait too many"])
    return call(work, len(waits) + 1, lambda seconds: sleep(next(left)))
