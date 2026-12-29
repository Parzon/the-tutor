layers, query_heads, key_value_heads, head_size = 32, 32, 8, 128
tokens, bytes_per_number = 8192, 2

cache = 0
for layer in range(layers):
    for tensor in ("keys", "values"):
        cache += tokens * key_value_heads * head_size * bytes_per_number
print(cache / 2**30)
