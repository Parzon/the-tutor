import asyncio

done = []


async def fetch(page, seconds):
    await asyncio.sleep(seconds)
    done.append(page)
    return page


async def main():
    pages = await asyncio.gather(fetch(1, 0.15), fetch(2, 0.25), fetch(3, 0.05))
    print(done, pages)


asyncio.run(main())
