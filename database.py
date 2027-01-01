import os
import sqlite3
from datetime import datetime, timedelta

import psycopg
from psycopg.rows import dict_row

DATABASE_URL = os.environ.get("DATABASE_URL")
TABLE_COUNT = 5


def get_db_connection():
    if DATABASE_URL:
        return psycopg.connect(DATABASE_URL, row_factory=dict_row)

    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn


def read(sql, values=()):
    if DATABASE_URL:
        sql = sql.replace("?", "%s")

    conn = get_db_connection()
    try:
        return conn.execute(sql, values).fetchall()
    finally:
        conn.close()


def write(sql, values=()):
    if DATABASE_URL:
        sql = sql.replace("?", "%s")

    conn = get_db_connection()
    try:
        conn.execute(sql, values)
        conn.commit()
    finally:
        conn.close()


def init_db():
    if DATABASE_URL:
        id_column = "id SERIAL PRIMARY KEY"
    else:
        id_column = "id INTEGER PRIMARY KEY AUTOINCREMENT"

    write(f"""
        CREATE TABLE IF NOT EXISTS menu_items (
            {id_column},
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            category TEXT NOT NULL,
            is_available INTEGER NOT NULL DEFAULT 1
        )
    """)
    write(f"""
        CREATE TABLE IF NOT EXISTS reservations (
            {id_column},
            name TEXT NOT NULL,
            phone TEXT NOT NULL,
            reservation_date TEXT NOT NULL,
            reservation_time TEXT NOT NULL,
            guests INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'new',
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
    """)
    write(f"""
        CREATE TABLE IF NOT EXISTS staff (
            {id_column},
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)


def add_menu_item(name, description, price, category):
    write(
        "INSERT INTO menu_items (name, description, price, category) VALUES (?, ?, ?, ?)",
        (name, description, price, category)
    )


def get_menu_items(category=None):
    if category:
        return read(
            "SELECT * FROM menu_items WHERE is_available = 1 AND category = ? ORDER BY id",
            (category,)
        )

    return read("SELECT * FROM menu_items WHERE is_available = 1 ORDER BY id")


def seed_menu_if_empty():
    if read("SELECT id FROM menu_items LIMIT 1"):
        return

    add_menu_item("Burgers", "Liellopa burgers ar frī kartupeļiem", 12.5, "ĒDIENS")
    add_menu_item("Grillēta vistas fileja", "Ar sezonas dārzeņiem", 11.0, "GRILS")
    add_menu_item("Limonāde", "Mājas limonāde ar piparmētru", 4.5, "DZĒRIENI")


def add_reservation(name, phone, reservation_date, reservation_time, guests):
    write(
        "INSERT INTO reservations (name, phone, reservation_date, reservation_time, guests) VALUES (?, ?, ?, ?, ?)",
        (name, phone, reservation_date, reservation_time, guests)
    )


def is_fully_booked(reservation_date, reservation_time):
    start = datetime.strptime(reservation_date + " " + reservation_time, "%Y-%m-%d %H:%M")
    two_hours_before = (start - timedelta(hours=2)).strftime("%Y-%m-%d %H:%M")
    two_hours_after = (start + timedelta(hours=2)).strftime("%Y-%m-%d %H:%M")

    booked = read("""
        SELECT id FROM reservations
        WHERE status != 'cancelled'
        AND reservation_date || ' ' || reservation_time > ?
        AND reservation_date || ' ' || reservation_time < ?
    """, (two_hours_before, two_hours_after))

    return len(booked) >= TABLE_COUNT


def get_reservations(from_date):
    return read("""
        SELECT * FROM reservations
        WHERE reservation_date >= ?
        ORDER BY reservation_date, reservation_time
    """, (from_date,))


def cancel_reservation(reservation_id):
    write(
        "UPDATE reservations SET status = 'cancelled' WHERE id = ?",
        (reservation_id,)
    )


def add_staff(username, password_hash):
    write(
        "INSERT INTO staff (username, password_hash) VALUES (?, ?)",
        (username, password_hash)
    )


def get_staff(username):
    staff = read("SELECT * FROM staff WHERE username = ?", (username,))
    return staff[0] if staff else None