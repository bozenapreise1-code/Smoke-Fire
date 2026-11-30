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
