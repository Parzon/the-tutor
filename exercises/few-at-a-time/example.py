# The same idea with threads: a counter with two places guards a shared printer.
import threading

guard = threading.BoundedSemaphore(2)
inside, peak, lock = 0, 0, threading.Lock()


def use_printer():
    global inside, peak
    with guard:
        with lock:
            inside += 1
            peak = max(peak, inside)
        threading.Event().wait(0.02)
        with lock:
            inside -= 1


threads = [threading.Thread(target=use_printer) for _ in range(6)]
[t.start() for t in threads]
[t.join() for t in threads]
print(peak)
# prints: 2
