import sqlite3
from pathlib import Path

DB = Path(__file__).with_name("database.db")


def db_init():
    connection = sqlite3.connect(DB)
    cursor = connection.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password_hashed TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS sessions (
        session_id TEXT PRIMARY KEY,
        user_id INTEGER NOT NULL,
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS places (
        place_id INTEGER PRIMARY KEY AUTOINCREMENT
        place_name
        place_type TEXT
        place_rating REAL
        mid_cost INTEGER
        number_of_reviews
    )
    ''')
    connection.commit()
    connection.close()


def db_register(username, password_hashed, email):
    connection = sqlite3.connect(DB)
    cursor = connection.cursor()
    cursor.execute('''
    INSERT INTO users (username, password_hashed, email)
    VALUES (?, ?, ?)
    ''', (username, password_hashed, email))
    connection.commit()
    connection.close()


def db_check_if_email_used(email):
    connection = sqlite3.connect(DB)
    cursor = connection.cursor()
    cursor.execute('''
    SELECT * FROM users WHERE email = ?
    ''', (email,))
    response = cursor.fetchall()
    connection.close()
    return response


def db_user_by_email(email):
    connection = sqlite3.connect(DB)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute('''
    SELECT * FROM users WHERE email = ?
    ''', (email,))
    response = cursor.fetchone()
    connection.close()
    return response


def db_create_session(session_id, user_id):
    connection = sqlite3.connect(DB)
    cursor = connection.cursor()
    cursor.execute('PRAGMA foreign_keys = ON')
    cursor.execute('''
    INSERT INTO sessions (session_id, user_id)
    VALUES (?, ?)
    ''', (session_id, user_id))
    connection.commit()
    connection.close()


def db_get_user_by_session(session_id):
    connection = sqlite3.connect(DB)
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute('''
    SELECT users.user_id, users.username, users.email
    FROM users JOIN sessions ON users.user_id = sessions.user_id
    WHERE session_id = ?
    ''', (session_id,))
    response = cursor.fetchone()
    connection.close()
    return response


def db_delete_session(session_id):
    if not session_id:
        return

    connection = sqlite3.connect(DB)
    cursor = connection.cursor()
    cursor.execute('''
    DELETE FROM sessions WHERE session_id = ?
    ''', (session_id,))
    connection.commit()
    connection.close()
