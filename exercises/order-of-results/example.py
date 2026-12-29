from concurrent.futures import ThreadPoolExecutor
from time import sleep


def work(seconds):
    sleep(seconds)
    return seconds


with ThreadPoolExecutor() as pool:
    print(list(pool.map(work, [0.2, 0.1])))  # map keeps the order of its input too
# prints: [0.2, 0.1]
