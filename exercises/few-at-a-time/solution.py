import asyncio


async def run_all(jobs, most):
    places = asyncio.Semaphore(most)

    async def run(job):
        async with places:
            return await job()

    return await asyncio.gather(*(run(job) for job in jobs))
