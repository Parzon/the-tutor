SCHEMA = "CREATE TABLE payments (message_id TEXT, amount INTEGER)"


def record(db, message_id, amount):
    db.execute("INSERT INTO payments VALUES (?, ?)", (message_id, amount))
    return True
