layers, query_heads, key_value_heads, head_size = 24, 16, 4, 64
tokens, bytes_per_number = 65536, 1

per_token = 0
for layer in range(layers):
    for tensor in ("keys", "values"):
        per_token += key_value_heads * head_size * bytes_per_number
print(tokens * per_token / 2**30)
