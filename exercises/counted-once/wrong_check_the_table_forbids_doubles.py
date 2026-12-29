SCHEMA = "CREATE TABLE payments (message_id TEXT, amount INTEGER)"


def record(db, message_id, amount):
    if db.execute("SELECT 1 FROM payments WHERE message_id = ?", (message_id,)).fetchone():
        return False
    db.execute("INSERT INTO payments VALUES (?, ?)", (message_id, amount))
    return True
