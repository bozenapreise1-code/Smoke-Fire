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
    conn.execute("""
            CREATE TABLE IF NOT EXISTS reservations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                reservation_date TEXT NOT NULL,
                reservation_time TEXT NOT NULL,
                guests INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'new',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS staff (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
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

def get_menu_items(category=None):
    conn = get_db_connection()
    if category:
        items = conn.execute("SELECT * FROM menu_items WHERE is_available = 1 AND category = ?",
                             (category,)
                             ).fetchall()
    else:
        items = conn.execute("SELECT * FROM menu_items WHERE is_available = 1"
                             ).fetchall()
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

def add_reservation(name, phone, reservation_date, reservation_time, guests):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO reservations (name, phone, reservation_date, reservation_time, guests) VALUES (?, ?, ?, ?, ?)",
        (name, phone, reservation_date, reservation_time, guests)
    )
    conn.commit()
    conn.close()

TABLE_COUNT = 5
def is_fully_booked(reservation_date, reservation_time):
    conn = get_db_connection()
    booked = conn.execute("""
        SELECT COUNT(*) FROM reservations
        WHERE status != 'cancelled'
        AND ABS(
            strftime('%s', reservation_date || ' ' || reservation_time)
            - strftime('%s', ? || ' ' || ?)
        ) <7200
    """, (reservation_date, reservation_time)).fetchone()[0]
    conn.close()
    return booked >= TABLE_COUNT

def add_staff(username, password_hash):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO staff (username, password_hash) VALUES (?, ?)",
        (username, password_hash)
    )
    conn.commit()
    conn.close()

def get_staff(username):
    conn = get_db_connection()
    staff = conn.execute(
        "SELECT * FROM staff WHERE username = ?",
        (username,)
    ).fetchone()
    conn.close()
    return staff

def get_reservations(from_date):
    conn = get_db_connection()
    reservations = conn.execute("""
        SELECT * FROM reservations
        WHERE reservation_date >= ?
        ORDER BY reservation_date, reservation_time
    """, (from_date,)).fetchall()
    conn.close()
    return reservations

def cancel_reservation(reservation_id):
    conn = get_db_connection()
    conn.execute(
        "UPDATE reservations SET status = 'cancelled' WHERE id = ?",
        (reservation_id,)
    )
    conn.commit()
    conn.close()
