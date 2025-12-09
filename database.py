import sqlite3
from contextlib import contextmanager

DATABASE_NAME = 'chatbot.db'

@contextmanager
def get_db():
    """Context manager for database connections"""
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()

def init_db():
    """Initialize the database with the users table"""
    with get_db() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                phone_number TEXT UNIQUE NOT NULL,
                email TEXT,
                name TEXT,
                age INTEGER,
                address TEXT,
                occupation TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()

def get_user_by_phone(phone_number):
    """Get user by phone number"""
    with get_db() as conn:
        cursor = conn.execute('SELECT * FROM users WHERE phone_number = ?', (phone_number,))
        row = cursor.fetchone()
        if row:
            return dict(row)
        return None

def create_user(phone_number, email=None, name=None, age=None, address=None, occupation=None, notes=None):
    """Create a new user"""
    with get_db() as conn:
        cursor = conn.execute(
            'INSERT INTO users (phone_number, email, name, age, address, occupation, notes) VALUES (?, ?, ?, ?, ?, ?, ?)',
            (phone_number, email, name, age, address, occupation, notes)
        )
        conn.commit()
        return cursor.lastrowid

def update_user(phone_number, **kwargs):
    """Update user information"""
    allowed_fields = ['email', 'name', 'age', 'address', 'occupation', 'notes']
    updates = {k: v for k, v in kwargs.items() if k in allowed_fields and v is not None}

    if not updates:
        return False

    # Always update the updated_at timestamp
    set_clause = ', '.join([f'{field} = ?' for field in updates.keys()]) + ', updated_at = CURRENT_TIMESTAMP'
    values = list(updates.values()) + [phone_number]

    with get_db() as conn:
        conn.execute(
            f'UPDATE users SET {set_clause} WHERE phone_number = ?',
            values
        )
        conn.commit()
        return True
