import asyncio

finished = []


async def work(name, seconds):
    await asyncio.sleep(seconds)
    finished.append(name)
    return name


async def main():
    results = await asyncio.gather(work("slow", 0.2), work("fast", 0.05))
    print(results, finished)


asyncio.run(main())
