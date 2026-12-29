# top-k looks at the count only: with k = 3 it keeps three tokens, whatever their shares are
flat, sharp = [0.26, 0.25, 0.25, 0.24], [0.97, 0.01, 0.01, 0.01]
print(round(sum(flat[:3]), 2), round(sum(sharp[:3]), 2))
# prints: 0.76 0.99
