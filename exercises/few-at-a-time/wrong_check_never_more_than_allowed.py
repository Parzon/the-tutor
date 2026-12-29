import asyncio


async def run_all(jobs, most):
    return await asyncio.gather(*(job() for job in jobs))
