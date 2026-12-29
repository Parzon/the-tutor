from math import fsum

# fsum keeps the parts that ordinary addition rounds off
numbers = [0.1] * 10
print(sum(numbers[:5]) + sum(numbers[5:]) == fsum(numbers), fsum(numbers) == 1.0)
# prints: True True
