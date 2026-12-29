# Judging a weather forecaster: what was said on a day is compared with the day it was said about.
said_for_tomorrow = ["rain", "sun", "sun", "rain"]
weather = ["sun", "rain", "sun", "rain"]
hits = [said == real for said, real in zip(said_for_tomorrow, weather[1:])]
print(sum(hits), "of", len(hits))
# prints: 2 of 3
