import sqlite3

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            is_available INTEGER NOT NULL DEFAULT 1
        )
    """)
    conn.commit()
    conn.close()

def add_menu_item(name, description, price, category):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO menu_items (name, description, price, category) VALUES (?, ?, ?, ?)",
        (name, description, price, category)
    )
    conn.commit()
    conn.close()

def get_menu_items():
    conn = get_db_connection()
    items = conn.execute("SELECT * FROM menu_items WHERE is_available = 1").fetchall()
    conn.close()
    return items

def seed_menu_if_empty():
    conn = get_db_connection()
    count = conn.execute("SELECT COUNT(*) FROM menu_items").fetchone()[0]

    if count == 0:
        starter_items = [
            ("Burgers", "Liellopa burgers ar frī kartupeļiem", 12.5, "ĒDIENS"),
            ("Grillēta vistas fileja", "Ar sezonas dārzeņiem", 11.0, "GRILS"),
            ("Limonāde", "Mājas limonāde ar piparmētru", 4.5, "DZĒRIENI")
        ]
        conn.executemany(
            "INSERT INTO menu_items (name, description, price, category) VALUES (?, ?, ?, ?)",
            starter_items
        )
        conn.commit()
        conn.close()