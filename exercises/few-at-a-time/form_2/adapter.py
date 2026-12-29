from exercise import run_named


async def run_all(jobs, most):
    got = await run_named({f"job {number}": job for number, job in enumerate(jobs)}, most)
    assert list(got) == [f"job {number}" for number in range(len(jobs))], f"the names came back as {list(got)}"
    return list(got.values())
