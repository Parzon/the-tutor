import asyncio


async def run_all(jobs, most):
    return [await job() for job in jobs]
