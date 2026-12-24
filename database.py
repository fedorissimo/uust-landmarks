import sqlite3
PAGE_SIZE = 30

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
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS admins (
        admin_id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL UNIQUE REFERENCES users(user_id)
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
        place_id INTEGER PRIMARY KEY AUTOINCREMENT,
        place_name TEXT,
        place_type TEXT,
        mid_cost INTEGER,
        number_of_reviews,
        place_description,
        place_order_time INTEGER,
        address TEXT,
        place_time TEXT
    )
    ''')
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS reviews (
        review_id INTEGER PRIMARY KEY,
        place_id INTEGER,
        user_id INTEGER,
        rating INTEGER CHECK(rating BETWEEN 1 AND 5),
        review_text TEXT,
        FOREIGN KEY (place_id) REFERENCES places(place_id),
        FOREIGN KEY (user_id) REFERENCES users(user_id)
    )
    ''')

    cursor.execute('PRAGMA table_info(places)')
    columns = [row[1] for row in cursor.fetchall()]
    if 'address' not in columns:
        cursor.execute('ALTER TABLE places ADD COLUMN address TEXT')
    if 'place_time' not in columns:
        cursor.execute('ALTER TABLE places ADD COLUMN place_time TEXT')
    cursor.execute('CREATE INDEX IF NOT EXISTS reviews_by_place ON reviews(place_id)')
    connection.commit()
    connection.close()


def db_register(username, password_hashed, email):
    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('''
    INSERT INTO users (username, password_hashed, email)
    VALUES (?, ?, ?)
    ''', (username, password_hashed, email))
    connection.commit()
    connection.close()


def db_check_if_email_used(email):
    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('''
    SELECT * FROM users WHERE email = ?
    ''', (email,))
    response = cursor.fetchall()
    connection.close()
    return response


def db_user_by_email(email):
    connection = sqlite3.connect('database.db')
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute('''
    SELECT * FROM users WHERE email = ?
    ''', (email,))
    response = cursor.fetchone()
    connection.close()
    return response


def db_create_session(session_id, user_id):
    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('PRAGMA foreign_keys = ON')
    cursor.execute('''
    INSERT INTO sessions (session_id, user_id)
    VALUES (?, ?)
    ''', (session_id, user_id))
    connection.commit()
    connection.close()


def db_get_user_by_session(session_id):
    connection = sqlite3.connect('database.db')
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute('''
    SELECT users.user_id, users.username, users.email, admins.admin_id
    FROM users JOIN sessions ON users.user_id = sessions.user_id
    LEFT JOIN admins ON admins.user_id = users.user_id
    WHERE session_id = ?
    ''', (session_id,))
    response = cursor.fetchone()
    connection.close()
    return response


def db_delete_session(session_id):
    if not session_id:
        return

    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('''
    DELETE FROM sessions WHERE session_id = ?
    ''', (session_id,))
    connection.commit()
    connection.close()



PLACE_SELECT = '''
    SELECT p.place_id, p.place_name, p.place_type, p.mid_cost,
           p.place_description, p.address, p.place_time, p.place_order_time,
           ROUND(AVG(r.rating), 1) AS place_rating
    FROM places p LEFT JOIN reviews r ON p.place_id = r.place_id
'''


def db_catalog(kind, low, high, sort, page):
    connection = sqlite3.connect('database.db')
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute('SELECT 1 FROM places LIMIT 1')
    if cursor.fetchone() is None:
        connection.close()
        return None, 0

    orders = {
        'name': 'p.place_name ASC',
        'name_desc': 'p.place_name DESC',
        'rating': 'place_rating DESC NULLS LAST',
        'rating_asc': 'place_rating ASC NULLS LAST',
        'time': 'p.place_order_time ASC NULLS LAST',
        'time_desc': 'p.place_order_time DESC NULLS LAST'
    }
    order = orders.get(sort, 'p.place_id')
    offset = (page - 1) * PAGE_SIZE

    filters = '''
        WHERE (? = '' OR p.place_type = ?)
          AND (? IS NULL OR p.mid_cost >= ?)
          AND (? IS NULL OR p.mid_cost <= ?)
    '''

    cursor.execute('SELECT COUNT(*) FROM places p ' + filters, (kind, kind, low, low, high, high))
    total = cursor.fetchone()[0]

    query = PLACE_SELECT + filters + f'''
        GROUP BY p.place_id
        ORDER BY {order}, p.place_id
        LIMIT ? OFFSET ?
    '''
    cursor.execute(query, (kind, kind, low, low, high, high, PAGE_SIZE, offset))

    places = [dict(row) for row in cursor.fetchall()]
    connection.close()
    return places, total
# Dear maintainer:
#
# When I wrote this code, only God and
# I knew how it worked.
# Now, only God knows it!
#
# Therefore, if you are trying to optimize
# this routine and it fails (most surely),
# please increase this counter as a
# warning for the next person:
#
# total_hours_wasted_here = 254


def db_place(place_id):
    connection = sqlite3.connect('database.db')
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute(PLACE_SELECT + ' WHERE p.place_id = ? GROUP BY p.place_id', (place_id,))
    place = cursor.fetchone()
    cursor.execute('''
        SELECT u.username, r.rating, r.review_text AS body
        FROM reviews r JOIN users u ON u.user_id = r.user_id
        WHERE r.place_id = ? ORDER BY r.review_id DESC
    ''', (place_id,))
    reviews = cursor.fetchall()
    connection.close()
    return dict(place) if place else None, reviews


def db_add_review(place_id, user_id, rating, text):
    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('PRAGMA foreign_keys = ON')
    with connection:
        cursor.execute('BEGIN IMMEDIATE')
        cursor.execute('''
            SELECT review_id FROM reviews
            WHERE place_id = ? AND user_id = ?
            LIMIT 1
        ''', (place_id, user_id))
        old_review = cursor.fetchone()

        if old_review is not None:
            cursor.execute('''
                DELETE FROM reviews WHERE place_id = ? AND user_id = ?
            ''', (place_id, user_id))

        cursor.execute('''
            INSERT INTO reviews (place_id, user_id, rating, review_text)
            SELECT place_id, ?, ?, ? FROM places WHERE place_id = ?
        ''', (user_id, rating, text, place_id))
        added = cursor.rowcount
    connection.close()
    return added


def db_add_place(name, place_type, mid_cost, description, address, place_time, order_time):
    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('''
        INSERT INTO places (place_name, place_type, mid_cost, place_description,
                            address, place_time, place_order_time)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (name, place_type, mid_cost, description, address, place_time, order_time))
    place_id = cursor.lastrowid
    connection.commit()
    connection.close()
    return place_id


def db_admin_lists():
    connection = sqlite3.connect('database.db')
    connection.row_factory = sqlite3.Row
    cursor = connection.cursor()
    cursor.execute('SELECT place_id, place_name, address FROM places ORDER BY place_id DESC')
    places = cursor.fetchall()
    cursor.execute('''
        SELECT r.review_id, r.place_id, r.review_text, r.rating, u.username, p.place_name
        FROM reviews r
        JOIN places p ON p.place_id = r.place_id
        JOIN users u ON u.user_id = r.user_id
        ORDER BY r.review_id DESC
    ''')
    reviews = cursor.fetchall()
    connection.close()
    return places, reviews


def db_delete_review(review_id):
    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('DELETE FROM reviews WHERE review_id = ?', (review_id,))
    deleted = cursor.rowcount
    connection.commit()
    connection.close()
    return deleted


def db_delete_place(place_id):
    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('PRAGMA foreign_keys = ON')
    cursor.execute('DELETE FROM reviews WHERE place_id = ?', (place_id,))
    cursor.execute('DELETE FROM places WHERE place_id = ?', (place_id,))
    deleted = cursor.rowcount
    connection.commit()
    connection.close()
    return deleted


def db_dai_mne_adminku(user_id):
    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('INSERT OR IGNORE INTO admins (user_id) VALUES (?)', (user_id,))
    connection.commit()
    connection.close()


def db_become_human(user_id):
    connection = sqlite3.connect('database.db')
    cursor = connection.cursor()
    cursor.execute('DELETE FROM admins WHERE user_id = ?', (user_id,))
    connection.commit()
    connection.close()