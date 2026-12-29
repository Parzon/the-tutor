import sqlite3

from exercise import SCHEMA, record


def database():
    db = sqlite3.connect(":memory:")
    db.execute(SCHEMA)
    return db


def total(db):
    return db.execute("SELECT count(*), sum(amount) FROM payments").fetchone()


def check_new_ones_count():
    db = database()
    assert record(db, "a", 5) is True
    assert record(db, "b", 5) is True
    assert total(db) == (2, 10), f"expected 2 payments of 10 in all, got {total(db)}"


def check_the_second_changes_nothing():
    db = database()
    record(db, "a", 5)
    again = record(db, "a", 7)
    assert again is False, f"a known id returned {again}"
    assert total(db) == (1, 5), f"expected 1 payment of 5, got {total(db)}"


def check_the_table_forbids_doubles():
    db = database()
    db.execute("INSERT INTO payments (message_id, amount) VALUES ('a', 5)")
    try:
        db.execute("INSERT INTO payments (message_id, amount) VALUES ('a', 5)")
    except sqlite3.IntegrityError:
        return
    raise AssertionError("another program could still insert the same id twice")
