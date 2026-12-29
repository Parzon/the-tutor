import asyncio


async def run_named(jobs, most):
    places = asyncio.Semaphore(most)

    async def run(job):
        async with places:
            return await job()

    results = await asyncio.gather(*(run(job) for job in jobs.values()))
    return dict(zip(jobs, results))
