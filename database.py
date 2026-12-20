import sqlite3


def db_init():
    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    password_hashed TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE
    )
    ''')
    connection.commit()
    connection.close()


def db_register(username, password_hashed, email):
    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('''
    INSERT INTO users (username, password_hashed, email) VALUES (?, ?, ?)
    ''', (username, password_hashed, email))
    connection.commit()
    connection.close()
