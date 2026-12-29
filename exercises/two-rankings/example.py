# A race over three days: points for places, not seconds, because the days had different lengths.
points = {1: 3, 2: 2, 3: 1}
days = [["ann", "ben", "cy"], ["ben", "cy", "ann"], ["ben", "ann", "cy"]]
totals = {}
for day in days:
    for place in points:
        totals[day[place - 1]] = totals.get(day[place - 1], 0) + points[place]
print(totals)
# prints: {'ann': 6, 'ben': 8, 'cy': 4}
