big = 2.0**60

one = 0.0
for number in (big, 3.0, -big):
    one += number

other = 0.0
for number in (big, -big, 3.0):
    other += number

print(one, other)
