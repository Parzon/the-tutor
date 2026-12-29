import asyncio

from exercise import run_all


class Counter:
    def __init__(self):
        self.now = self.peak = 0

    def job(self, number, seconds=0.02):
        async def work():
            self.now += 1
            self.peak = max(self.peak, self.now)
            await asyncio.sleep(seconds)
            self.now -= 1
            return number

        return work


def check_results_in_order():
    c = Counter()
    jobs = [c.job(0, 0.03), c.job(1, 0.01), c.job(2, 0.02)]
    for most in (3, 2):
        got = asyncio.run(run_all(jobs, most))
        assert list(got) == [0, 1, 2], f"3 jobs, {most} at a time: expected [0, 1, 2], got {got}"


def check_never_more_than_allowed():
    c = Counter()
    asyncio.run(run_all([c.job(n) for n in range(7)], 2))
    assert c.peak <= 2, f"{c.peak} jobs ran at once, 2 were allowed"


def check_they_do_run_together():
    c = Counter()
    asyncio.run(run_all([c.job(n) for n in range(6)], 3))
    assert c.peak == 3, f"3 jobs were allowed at once, only {c.peak} ran"


def check_nothing_to_do():
    assert list(asyncio.run(run_all([], 2))) == []
