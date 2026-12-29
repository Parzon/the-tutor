# The length of a vector with huge parts: x*x overflows, so scale first and scale back afterwards.
from math import sqrt


def length(x, y):
    scale = abs(x) + abs(y)
    return scale * sqrt((x / scale) ** 2 + (y / scale) ** 2)


print(f"{length(3e200, 4e200):.3g}")
# prints: 5e+200
