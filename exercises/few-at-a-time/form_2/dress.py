async def run_named(jobs, most):
    return dict(zip(jobs, await run_all(list(jobs.values()), most)))
