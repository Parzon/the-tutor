# A scripted learner, eight pretended days

Made by `tools/play.py` with the real program, the real sandbox and no model: every block is what the terminal showed. The learner's answers are written in the script.

## Tuesday, 29 December: the first evening

```
$ the-tutor next ai
New.

1. Memory for one long conversation

A model with 32 layers uses grouped-query attention: 32 query heads, 8 key-value
heads, 128 numbers per head, 2 bytes per number. How many GiB does its cache
take for 8,192 tokens?

    layers, query_heads, key_value_heads, head_size = 32, 32, 8, 128
    tokens, bytes_per_number = 8192, 2

    cache = 0
    for layer in range(layers):
        for tensor in ("keys", "values"):
            cache += tokens * key_value_heads * head_size * bytes_per_number
    print(cache / 2**30)

What does it print? Commit with: try
```
```
$ the-tutor hint
Try first, and say how sure you are. There is no hint before that.
```
```
$ the-tutor try
It prints: 4.0
Because: 32 heads each keep their part
How sure are you, 0 to 100? 85
Wrong. That is not what it prints.
You were 85% sure, so this one goes to the Museum.
Try again, or ask for a hint.
```
```
$ the-tutor museum
The Museum of Wrong Guesses: 1 on show

29 Dec 2026  Memory for one long conversation  (85% sure)
    You said: 4.0
    Because: 32 heads each keep their part
    The truth is covered until you have done it again.
    Not met again yet.
```
```
$ the-tutor hint
Hint 1 of 4, a question:
Your number fits a model in which every query head has its own partner. What
does this configuration share?
```
```
$ the-tutor hint
You have had the hint for try 1. Try again with it; next comes a pointer to the source.
```
```
$ the-tutor try
It prints: 4
Because: surely the same number
How sure are you, 0 to 100? 85
That is the same answer as in try 1. Change something first.
```
```
$ the-tutor try
It prints: 1.0
Because: 8 heads are shared by all queries, times two for keys and values
How sure are you, 0 to 100? 75
Right.

The cache holds keys and values, never queries: 2 x 32 layers x 8 heads x 128 x
8,192 tokens x 2 bytes = 1 GiB. The number of query heads does not matter, which
is the whole point of grouping. Doubling the context doubles this for every
conversation held at once.

It comes back in 1 day, on 30 December.
```

The second exercise. The program is killed while the answer is being judged.

```
$ the-tutor next python
New.

2. Two ways to make three functions

The same functions are made twice, once in a list and once in a generator. Then
each is called.

    in_list = [lambda: i for i in range(3)]
    in_generator = (lambda: i for i in range(3))
    print([f() for f in in_list], [f() for f in in_generator])

What does it print? Commit with: try
```
```
$ the-tutor try
It prints: [2, 2, 2] [2, 2, 2]
Because: it is the same function in both lines
How sure are you, 0 to 100? 95
Killed
```

(kill -9 while the program ran; in the record the try is not judged at this moment)

```
$ the-tutor show
2. Two ways to make three functions

The same functions are made twice, once in a list and once in a generator. Then
each is called.

    in_list = [lambda: i for i in range(3)]
    in_generator = (lambda: i for i in range(3))
    print([f() for f in in_list], [f() for f in in_generator])

What does it print? Commit with: try

Try 1, 95% sure, wrong: [2,2,2][2,2,2]
```
```
$ the-tutor hint
Hint 1 of 4, a question:
You treat both lines alike. How many steps has the loop of the generator taken
when its first function is called?
```
```
$ the-tutor try
It prints: [2, 2, 2] [0, 1, 2]
Because: the generator is still at its own step when f is called
How sure are you, 0 to 100? 80
Right.

A function looks its free names up when it is called, not when it is made. The
list is finished before the first call, so all three see the last value. The
generator hands out one function at a time and waits, so each is called while
the loop still stands at its own value.

It comes back in 1 day, on 30 December.
```

The third exercise is code.

```
$ the-tutor next ai
New.

3. Softmax without overflow

Write `softmax(scores)` for a list of floats: each share is exp(score) divided
by the sum of all exp(score). It must also work for scores such as 1000 or
-1000, where exp gives an error or only zeros.

Your file: ~/.local/share/the-tutor/work/0003-calm-softmax.py

Open it with: edit    Run it with: try
```
```
$ the-tutor try
What did you change, and why? (may be empty) 
How sure are you, 0 to 100? 50
The file is still as you got it. Change something first.
```

The learner edits the file. It handles large scores only.

```py
from math import exp

def softmax(scores):
    powers = [exp(min(score, 700.0)) if max(scores) <= 700 else exp(score - max(scores)) for score in scores]
    total = sum(powers)
    return [power / total for power in powers]
```
```
$ the-tutor try
What did you change, and why? (may be empty) limited the exponent
How sure are you, 0 to 100? 90
Not yet.
    failed: check_very_negative_scores
    ZeroDivisionError (your line 7): float division by zero
You were 90% sure, so this one goes to the Museum.
Try again, or ask for a hint.
```

The learner edits the file. A second thought, without any hint.

```py
from math import exp

def softmax(scores):
    largest = max(scores)
    powers = [exp(score - largest) for score in scores]
    total = sum(powers)
    return [power / total for power in powers]
```
```
$ the-tutor try
What did you change, and why? (may be empty) only distances matter, so I take off the largest
How sure are you, 0 to 100? 85
Right. Every check passes.

Shares do not change when all scores move by the same amount. Taking the largest
score off makes the largest exponent 0, so nothing overflows and at least one
term is 1. Terms far below become 0, which is right to machine precision.
Libraries go one step further and stay in log space for the loss.

It comes back in 1 day, on 30 December.
```

The fourth: this learner needs the whole ladder.

```
$ the-tutor next python
New.

4. Many jobs, few at a time

Write `run_all(jobs, most)`. `jobs` is a list of functions without arguments,
each returning a coroutine. Run them all with at most `most` running at any
moment, and return their results in the order of `jobs`.

Your file: ~/.local/share/the-tutor/work/0004-few-at-a-time.py

Open it with: edit    Run it with: try
```

The learner edits the file.

```py
import asyncio

async def run_all(jobs, most):
    return [await job() for job in jobs]
```
```
$ the-tutor try
What did you change, and why? (may be empty) 
How sure are you, 0 to 100? 80
Not yet.
    failed: check_they_do_run_together
    AssertionError: 3 jobs were allowed at once, only 1 ran
You were 80% sure, so this one goes to the Museum.
Try again, or ask for a hint.
```
```
$ the-tutor hint
Hint 1 of 4, a question:
Your jobs are correct and slow. While one of them sleeps, which line is your
function standing on?
```

The learner edits the file.

```py
import asyncio

async def run_all(jobs, most):
    return await asyncio.gather(*[job() for job in jobs])
```
```
$ the-tutor try
What did you change, and why? (may be empty) 
How sure are you, 0 to 100? 60
Not yet.
    failed: check_never_more_than_allowed
    AssertionError: 7 jobs ran at once, 2 were allowed
Try again, or ask for a hint.
```
```
$ the-tutor hint
Hint 2 of 4, a pointer to the source:
asyncio has a class for exactly this kind of counter, among its synchronisation
primitives.
https://docs.python.org/3/library/asyncio-sync.html
```

The learner edits the file.

```py
import asyncio

async def run_all(jobs, most):
    return await asyncio.gather(*[job() for job in jobs[:most]])
```
```
$ the-tutor try
What did you change, and why? (may be empty) 
How sure are you, 0 to 100? 30
Not yet.
    failed: check_results_in_order
    AssertionError: 3 jobs, 2 at a time: expected [0, 1, 2], got [0, 1]
Try again, or ask for a hint.
```
```
$ the-tutor hint
Hint 3 of 4, a similar solved example:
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
```

The learner edits the file.

```py
import asyncio

async def run_all(jobs, most):
    return list(jobs)
```
```
$ the-tutor try
What did you change, and why? (may be empty) 
How sure are you, 0 to 100? 30
Not yet.
    failed: check_results_in_order
    AssertionError: 3 jobs, 3 at a time: expected [0, 1, 2], got [<function Counter.job.<locals>.work at 0x760938244f40>, <function Counter.job.<locals>.work at 0x760938107600>, <function Counter.job.<locals>.work at 0x76093780cd60>]
Try again, or ask for a hint.
```
```
$ the-tutor hint
Hint 4 of 4, the answer:
import asyncio

async def run_all(jobs, most):
    places = asyncio.Semaphore(most)

    async def run(job):
        async with places:
            return await job()

    return await asyncio.gather(*(run(job) for job in jobs))

A semaphore holds `most` places. Each job takes one before it starts and gives
it back in every case, also when it fails, because of `async with`. gather keeps
the order. The job must be called inside the semaphore, or its work may begin
too early. The same few lines protect a model server with three slots.

It comes back in 1 day, on 30 December.
```
```
$ the-tutor next
Nothing is due, and today's new ones are done. More anyway: next --more
```

The four new ones of the day are done, but this learner wants one in Rust.

```
$ the-tutor next rust --more
New.

5. Rustlings: intro2

Make it compile and run. What to change is said in the file.

Your file: ~/.local/share/the-tutor/work/0005-rust-intro2.rs

Open it with: edit    Run it with: try
```

The learner edits the file.

```rs
fn main() {
    // `println!` instead of `printline!`.
    println!("Hello world!");
}
```
```
$ the-tutor try
What did you change, and why? (may be empty) the macro has another name
How sure are you, 0 to 100? 95
Right. Every check passes.

Read on: https://doc.rust-lang.org/rust-by-example/hello.html

It comes back in 2 days, on 31 December.
```

On the way to the kitchen, by voice:

> **Learner:** What is due today?
>
> **Tutor:** Nothing is due for review today. I have a new question for you, if you like.

> **Learner:** Quiz me.
>
> **Tutor:** New. A Python function uses a variable from outside. When does it look up the value?

> **Learner:** Give me a hint.
>
> **Tutor:** Try first, and say how sure you are. There is no hint before that. What is your answer?

> **Learner:** When it is defined, and I'm ninety percent sure.
>
> **Tutor:** No. You were 90 percent sure. It goes to the Museum. Do you want to try again, or a hint?

> **Learner:** Hint!
>
> **Tutor:** Think of functions made in a loop that are called after the loop. Which value do they see?

> **Learner:** When it is called.
>
> **Tutor:** And how sure are you, from zero to a hundred?

> **Learner:** Seventy.
>
> **Tutor:** Right. That is why functions made in a loop all see the last value of the loop variable. New. Which two tensors does a language model keep for each earlier token, so that it need not compute them again?

> **Learner:** Stop.
>
> **Tutor:** Good. We go on whenever you like.

## Wednesday, 30 December: what was not known yet comes back

```
$ the-tutor due
A review is due.
```
```
$ the-tutor museum
The Museum of Wrong Guesses: 5 on show

29 Dec 2026  Memory for one long conversation  (85% sure)
    You said: 4.0
    Because: 32 heads each keep their part
    The truth is covered until you have done it again.
    Not met again yet.

29 Dec 2026  Two ways to make three functions  (95% sure)
    You said: [2, 2, 2] [2, 2, 2]
    Because: it is the same function in both lines
    The truth is covered until you have done it again.
    Not met again yet.

29 Dec 2026  Softmax without overflow  (90% sure)
    It failed at: check_very_negative_scores
    Because: limited the exponent
    The truth is covered until you have done it again.
    Not met again yet.

29 Dec 2026  Many jobs, few at a time  (80% sure)
    It failed at: check_they_do_run_together
    The truth is covered until you have done it again.
    Not met again yet.

29 Dec 2026  When a function looks up a name  (90% sure)
    You said: when it is defined
    The truth is covered until you have done it again.
    Not met again yet.
```

The same exercise, in another form: remembering the number 1.0 does not help.

```
$ the-tutor next
Back for review: due today.

8. Memory for one long conversation

A small model with 24 layers uses grouped-query attention: 16 query heads, 4
key-value heads, 64 numbers per head, 1 byte per number. How many GiB does its
cache take for 65,536 tokens?

    layers, query_heads, key_value_heads, head_size = 24, 16, 4, 64
    tokens, bytes_per_number = 65536, 1

    per_token = 0
    for layer in range(layers):
        for tensor in ("keys", "values"):
            per_token += key_value_heads * head_size * bytes_per_number
    print(tokens * per_token / 2**30)

What does it print? Commit with: try
```
```
$ the-tutor try
It prints: 0.75
Because: 2 x 24 layers x 4 heads x 64 x 65536 x 1 byte
How sure are you, 0 to 100? 95
Right.

The cache holds keys and values, never queries: 2 x 24 layers x 4 heads x 64 x
65,536 tokens x 1 byte = 0.75 GiB. The number of query heads does not matter,
which is the whole point of grouping. Doubling the context doubles this for
every conversation held at once.

It comes back in 2 days, on 01 January.
```
```
$ the-tutor next
Back for review: due today.

9. The logarithm of a sum of exponentials

Write `log_sum(scores)` for a list of floats: the logarithm of the sum of all
exp(score). It must also work for scores such as 1000 or -1000, where exp gives
an error or only zeros. (The checks make softmax out of it: each share is
exp(score - log_sum).)

Your file: ~/.local/share/the-tutor/work/0009-calm-softmax.py

Open it with: edit    Run it with: try
```

The learner edits the file. The idea is the same, the function is not.

```py
from math import exp, log

def log_sum(scores):
    top = max(scores)
    return top + log(sum(exp(score - top) for score in scores))
```
```
$ the-tutor try
What did you change, and why? (may be empty) take off the largest score
How sure are you, 0 to 100? 95
Right. Every check passes.

Adding a number to all scores adds it to the result. So take the largest score
off, sum up, and add it again at the end: the largest exponent is 0, nothing
overflows and the sum is at least 1. Every loss in a language model is computed
like this, in log space.

It comes back in 5 days, on 04 January.
```
```
$ the-tutor next
Back for review: due today.

10. Named jobs, few at a time

Write `run_named(jobs, most)`. `jobs` is a dictionary from a name to a function
without arguments that returns a coroutine. Run them all with at most `most`
running at any moment, and return a dictionary from each name to its result, in
the order of `jobs`.

Your file: ~/.local/share/the-tutor/work/0010-few-at-a-time.py

Open it with: edit    Run it with: try
```

The learner edits the file.

```py
import asyncio

async def run_named(jobs, most):
    places = asyncio.Semaphore(most)

    async def run(job):
        async with places:
            return await job()

    results = await asyncio.gather(*(run(job) for job in jobs.values()))
    return dict(zip(jobs, results))
```
```
$ the-tutor try
What did you change, and why? (may be empty) a semaphore holds the places
How sure are you, 0 to 100? 90
Right. Every check passes.

A semaphore holds `most` places. Each job takes one before it starts and gives
it back in every case, also when it fails, because of `async with`. gather keeps
the order. The job must be called inside the semaphore, or its work may begin
too early. The same few lines protect a model server with three slots.

It comes back in 2 days, on 01 January.
```
```
$ the-tutor next
Back for review: due today.

11. Two ways to make two functions

The same functions are made twice, once in a list and once in a generator. Then
each is called.

    one_by_one = (lambda: step * 10 for step in (1, 2))
    at_once = [lambda: step * 10 for step in (1, 2)]
    print([f() for f in one_by_one], [f() for f in at_once])

What does it print? Commit with: try
```
```
$ the-tutor try
It prints: [10, 20] [10, 20]
Because: hm, was it the generator?
How sure are you, 0 to 100? 40
Wrong. That is not what it prints.
Try again, or ask for a hint.
```
```
$ the-tutor try
It prints: [10, 20] [20, 20]
Because: names are looked up at the call; the generator waits
How sure are you, 0 to 100? 95
Right.

A function looks its free names up when it is called, not when it is made. The
list is finished before the first call, so all of them see the last value. The
generator hands out one function at a time and waits, so each is called while
the loop still stands at its own value.

It comes back in 1 day, on 31 December.
```

## Tuesday, 5 January: a week later

```
$ the-tutor next
Back for review: due 5 days ago.

12. Two ways to make three functions

The same functions are made twice, once in a list and once in a generator. Then
each is called.

    tags = [lambda: letter for letter in "xyz"]
    print([tag() for tag in tags], [tag() for tag in (lambda: letter for letter in "xyz")])

What does it print? Commit with: try
```
```
$ the-tutor try
It prints: ['z', 'z', 'z'] ['x', 'y', 'z']
Because: names are looked up at the call; the generator waits
How sure are you, 0 to 100? 95
Right.

A function looks its free names up when it is called, not when it is made. The
list is finished before the first call, so all three see the last value. The
generator hands out one function at a time and waits, so each is called while
the loop still stands at its own value.

It comes back in 1 day, on 06 January.
```
```
$ the-tutor next
Back for review: due 5 days ago.

13. Rustlings: intro2

Make it compile and run. What to change is said in the file.

Your file: ~/.local/share/the-tutor/work/0013-rust-intro2.rs

Open it with: edit    Run it with: try
```

The learner edits the file.

```rs
fn main() {
    // `println!` instead of `printline!`.
    println!("Hello world!");
}
```
```
$ the-tutor try
What did you change, and why? (may be empty) println
How sure are you, 0 to 100? 95
Right. Every check passes.

Read on: https://doc.rust-lang.org/rust-by-example/hello.html

It comes back in 21 days, on 26 January.
```
```
$ the-tutor next
Back for review: due 4 days ago.

14. How long a conversation fits

The cache of a model may take 4 GiB. It has 32 layers and uses grouped-query
attention: 32 query heads, 8 key-value heads, 128 numbers per head, 2 bytes per
number. How many tokens fit?

    layers, query_heads, key_value_heads, head_size = 32, 32, 8, 128
    room, bytes_per_number = 4 * 2**30, 2

    per_token = 0
    for layer in range(layers):
        for tensor in ("keys", "values"):
            per_token += key_value_heads * head_size * bytes_per_number
    print(room // per_token)

What does it print? Commit with: try
```
```
$ the-tutor try
It prints: 32768
Because: 128 KiB for each token
How sure are you, 0 to 100? 95
Right.

The cache holds keys and values, never queries: 2 x 32 layers x 8 heads x 128 x
2 bytes = 128 KiB for each token, and 4 GiB hold 32,768 of these. The number of
query heads does not matter, which is the whole point of grouping. This is the
sum to do before promising a context length.

It comes back in 10 days, on 15 January.
```
> **Learner:** What is due today?
>
> **Tutor:** One spoken question is due. In the terminal, 2 exercises are due: Many jobs, few at a time, Softmax without overflow. Say: quiz me.

```
$ the-tutor museum
The Museum of Wrong Guesses: 5 on show

29 Dec 2026  Memory for one long conversation  (85% sure)
    You said: 4.0
    Because: 32 heads each keep their part
    The belief behind it: The cache grows with the number of query heads.
    It prints: 1.0
    Laid to rest: right at first try when it came back.

29 Dec 2026  Two ways to make three functions  (95% sure)
    You said: [2, 2, 2] [2, 2, 2]
    Because: it is the same function in both lines
    The belief behind it: A generator behaves like a list that is written with other brackets.
    It prints: [2, 2, 2] [0, 1, 2]
    Laid to rest: right at first try when it came back.

29 Dec 2026  Softmax without overflow  (90% sure)
    It failed at: check_very_negative_scores
    Because: limited the exponent
    The truth is covered until you have done it again.
    Laid to rest: right at first try when it came back.

29 Dec 2026  Many jobs, few at a time  (80% sure)
    It failed at: check_they_do_run_together
    The truth is covered until you have done it again.
    Laid to rest: right at first try when it came back.

29 Dec 2026  When a function looks up a name  (90% sure)
    You said: when it is defined
    The truth is covered until you have done it again.
    Not met again yet.
```
```
$ the-tutor progress
6 exercises met, 3 due now.

How sure you were, and how often the first try was right:
    0 to  49%   0 of 1
   50 to  69%   nothing yet
   70 to  89%   0 of 2
   90 to 100%   7 of 10

Known again later, first try, no help (this is what counts as learned):
  1 to 6 days      5 of 6
  7 to 29 days     1 of 1
  30 days or more  nothing yet
```
