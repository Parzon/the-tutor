# Two discounts in a row are one factor, because each of them is linear.
price, first, second = 200.0, 0.5, 0.8
step_by_step = (price * first) * second
at_once = price * (first * second)
print(step_by_step, at_once)
# prints: 80.0 80.0
