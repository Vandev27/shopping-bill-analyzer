import hashlib
from pathlib import Path
import sqlite3
import pandas as pd

DB_PATH = Path("database/users_data.db")


def get_connection():
  DB_PATH.parent.mkdir(exist_ok=True)
  return sqlite3.connect(DB_PATH)


def hash_password(password):
  return hashlib.sha256(password.encode("utf-8")).hexdigest()


def init_db():
  conn = get_connection()
  cur = conn.cursor()

  cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

  cur.execute("""
        CREATE TABLE IF NOT EXISTS bills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            store TEXT NOT NULL,
            item TEXT NOT NULL,
            category TEXT NOT NULL,
            qty INTEGER NOT NULL,
            unit_price REAL NOT NULL,
            total REAL NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

  conn.commit()
  conn.close()


def add_user(username, password):
  conn = get_connection()
  cur = conn.cursor()
  try:
    cur.execute(
        "INSERT INTO users (username, password) VALUES (?, ?)",
        (username, hash_password(password)),
    )
    conn.commit()
    return True
  except sqlite3.IntegrityError:
    return False
  finally:
    conn.close()


def verify_user(username, password):
  conn = get_connection()
  cur = conn.cursor()
  cur.execute(
      "SELECT id FROM users WHERE username = ? AND password = ?",
      (username, hash_password(password)),
  )
  row = cur.fetchone()
  conn.close()
  return row[0] if row else None


def add_bill(user_id, date, store, item, category, qty, unit_price):
  total = qty * unit_price
  conn = get_connection()
  cur = conn.cursor()
  cur.execute(
      """
        INSERT INTO bills (user_id, date, store, item, category, qty, unit_price, total)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """,
      (user_id, date, store, item, category, qty, unit_price, total),
  )
  conn.commit()
  conn.close()


def get_user_bills(user_id):
  conn = get_connection()
  df = pd.read_sql_query(
      (
          "SELECT date, store, item, category, qty, unit_price, total FROM"
          " bills WHERE user_id = ? ORDER BY date DESC"
      ),
      conn,
      params=(user_id,),
  )
  conn.close()
  return df