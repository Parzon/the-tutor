# The same thought for a value in memory: build the new one aside, then swap it in with one assignment.
settings = {"mode": "old"}


def reload(lines):
    global settings
    fresh = {}
    for line in lines:
        key, value = line.split("=")  # may raise; `settings` has not been touched yet
        fresh[key] = value
    settings = fresh


try:
    reload(["mode=new", "broken"])
except ValueError:
    print(settings)
# prints: {'mode': 'old'}
