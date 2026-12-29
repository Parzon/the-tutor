def join_ids(ids, new_id):
    merged = merge_step([chr(1000 + number) for number in ids])
    joined = next((token for token in merged if len(token) == 2), None)
    if joined is None:
        return None, ids
    return tuple(ord(sign) - 1000 for sign in joined), [new_id if len(t) == 2 else ord(t) - 1000 for t in merged]
