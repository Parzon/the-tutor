import asyncio

finished = []


async def work(name, seconds):
    await asyncio.sleep(seconds)
    finished.append(name)
    return name


async def main():
    results = await asyncio.gather(work("a", 0.25), work("b", 0.05), work("c", 0.15))
    print(results.index("b"), finished.index("b"))


asyncio.run(main())
