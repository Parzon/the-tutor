# Multi-head attention without sharing: 12 layers, 12 heads of 64 numbers, 4 bytes, 1,024 tokens, in MiB
print(2 * 12 * 12 * 64 * 1024 * 4 / 2**20)
# prints: 72.0
