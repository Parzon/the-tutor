SCHEMA = "CREATE TABLE payments (message_id TEXT PRIMARY KEY, amount INTEGER)"


def record(db, message_id, amount):
    done = db.execute(
        "INSERT INTO payments VALUES (?, ?) ON CONFLICT (message_id) DO NOTHING", (message_id, amount)
    )
    return done.rowcount == 1
