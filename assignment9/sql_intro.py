import sqlite3

# Task 1 - connect to (and create) the magazines database
# Task 2 - create the tables
# Task 3 - functions to add data, without duplicates
# Task 4 - queries


# ---------- Task 2: table definitions ----------
# publishers -> magazines is one-to-many, so the foreign key lives in magazines.
# subscribers <-> magazines is many-to-many, so subscriptions is the join table
# and holds a foreign key to each side.

def create_tables(cursor):
    try:
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS publishers (
            publisher_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS magazines (
            magazine_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            publisher_id INTEGER NOT NULL,
            FOREIGN KEY (publisher_id) REFERENCES publishers (publisher_id)
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscribers (
            subscriber_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            subscription_id INTEGER PRIMARY KEY,
            subscriber_id INTEGER NOT NULL,
            magazine_id INTEGER NOT NULL,
            expiration_date TEXT NOT NULL,
            FOREIGN KEY (subscriber_id) REFERENCES subscribers (subscriber_id),
            FOREIGN KEY (magazine_id) REFERENCES magazines (magazine_id)
        )
        """)
        print("Tables created.")
    except sqlite3.Error as e:
        print(f"Error creating tables: {e}")


# ---------- Task 3: add functions ----------

def add_publisher(cursor, name):
    try:
        cursor.execute("INSERT INTO publishers (name) VALUES (?)", (name,))
    except sqlite3.IntegrityError:
        print(f"Publisher '{name}' is already in the database.")
    except sqlite3.Error as e:
        print(f"Error adding publisher {name}: {e}")


def add_magazine(cursor, name, publisher_name):
    try:
        # look up the publisher's id so we can use it as the foreign key
        cursor.execute("SELECT publisher_id FROM publishers WHERE name = ?", (publisher_name,))
        result = cursor.fetchone()
        if result is None:
            print(f"There is no publisher named '{publisher_name}'.")
            return
        publisher_id = result[0]
        cursor.execute("INSERT INTO magazines (name, publisher_id) VALUES (?, ?)", (name, publisher_id))
    except sqlite3.IntegrityError:
        print(f"Magazine '{name}' is already in the database.")
    except sqlite3.Error as e:
        print(f"Error adding magazine {name}: {e}")


def add_subscriber(cursor, name, address):
    # name and address aren't unique on their own, so check the pair myself
    try:
        cursor.execute("SELECT subscriber_id FROM subscribers WHERE name = ? AND address = ?", (name, address))
        if cursor.fetchone() is not None:
            print(f"Subscriber {name} at {address} is already in the database.")
            return
        cursor.execute("INSERT INTO subscribers (name, address) VALUES (?, ?)", (name, address))
    except sqlite3.Error as e:
        print(f"Error adding subscriber {name}: {e}")


def add_subscription(cursor, subscriber_name, address, magazine_name, expiration_date):
    try:
        cursor.execute("SELECT subscriber_id FROM subscribers WHERE name = ? AND address = ?",
                       (subscriber_name, address))
        result = cursor.fetchone()
        if result is None:
            print(f"There is no subscriber {subscriber_name} at {address}.")
            return
        subscriber_id = result[0]

        cursor.execute("SELECT magazine_id FROM magazines WHERE name = ?", (magazine_name,))
        result = cursor.fetchone()
        if result is None:
            print(f"There is no magazine named '{magazine_name}'.")
            return
        magazine_id = result[0]

        # same subscriber + same magazine = duplicate
        cursor.execute("SELECT subscription_id FROM subscriptions WHERE subscriber_id = ? AND magazine_id = ?",
                       (subscriber_id, magazine_id))
        if cursor.fetchone() is not None:
            print(f"{subscriber_name} already subscribes to {magazine_name}.")
            return

        cursor.execute(
            "INSERT INTO subscriptions (subscriber_id, magazine_id, expiration_date) VALUES (?, ?, ?)",
            (subscriber_id, magazine_id, expiration_date))
    except sqlite3.Error as e:
        print(f"Error adding subscription: {e}")


# ---------- Task 4: queries ----------

def print_rows(title, rows):
    print(f"\n{title}")
    for row in rows:
        print(row)


def run_queries(cursor, publisher_name):
    try:
        cursor.execute("SELECT * FROM subscribers")
        print_rows("All subscribers:", cursor.fetchall())

        cursor.execute("SELECT * FROM magazines ORDER BY name")
        print_rows("All magazines, sorted by name:", cursor.fetchall())

        cursor.execute("""
            SELECT m.magazine_id, m.name, p.name
            FROM magazines m
            JOIN publishers p ON m.publisher_id = p.publisher_id
            WHERE p.name = ?
        """, (publisher_name,))
        print_rows(f"Magazines published by {publisher_name}:", cursor.fetchall())
    except sqlite3.Error as e:
        print(f"Error running queries: {e}")


# ---------- main ----------

conn = None
try:
    with sqlite3.connect("../db/magazines.db") as conn:
        conn.execute("PRAGMA foreign_keys = 1")
        print("Connected to magazines.db")
        cursor = conn.cursor()

        create_tables(cursor)

        add_publisher(cursor, "Future plc")
        add_publisher(cursor, "Condé Nast")
        add_publisher(cursor, "Hearst")

        add_magazine(cursor, "PC Gamer", "Future plc")
        add_magazine(cursor, "T3", "Future plc")
        add_magazine(cursor, "Wired", "Condé Nast")
        add_magazine(cursor, "The New Yorker", "Condé Nast")
        add_magazine(cursor, "Popular Mechanics", "Hearst")

        add_subscriber(cursor, "Maria Lopez", "12 Oak St, Morganton, NC")
        add_subscriber(cursor, "Tom Becker", "88 Main St, Asheville, NC")
        add_subscriber(cursor, "Priya Shah", "5 Elm Ct, Hickory, NC")
        add_subscriber(cursor, "Tom Becker", "301 Pine Rd, Raleigh, NC")  # same name, different person

        add_subscription(cursor, "Maria Lopez", "12 Oak St, Morganton, NC", "Wired", "2027-06-30")
        add_subscription(cursor, "Maria Lopez", "12 Oak St, Morganton, NC", "PC Gamer", "2027-01-31")
        add_subscription(cursor, "Tom Becker", "88 Main St, Asheville, NC", "Popular Mechanics", "2027-03-15")
        add_subscription(cursor, "Priya Shah", "5 Elm Ct, Hickory, NC", "The New Yorker", "2027-12-31")
        add_subscription(cursor, "Tom Becker", "301 Pine Rd, Raleigh, NC", "T3", "2027-09-01")

        conn.commit()
        print("Data added.")

        run_queries(cursor, "Condé Nast")

except sqlite3.Error as e:
    print(f"Database error: {e}")
finally:
    if conn:
        conn.close()
        print("\nConnection closed.")
