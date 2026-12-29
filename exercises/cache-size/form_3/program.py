layers, query_heads, key_value_heads, head_size = 32, 32, 8, 128
room, bytes_per_number = 4 * 2**30, 2

per_token = 0
for layer in range(layers):
    for tensor in ("keys", "values"):
        per_token += key_value_heads * head_size * bytes_per_number
print(room // per_token)
