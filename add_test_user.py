import sqlite3
import hashlib

DATABASE = 'railway.db'

def add_test_user():
    name = 'Test User'
    email = 'test@example.com'
    password = 'password'
    is_admin = False
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    with sqlite3.connect(DATABASE) as conn:
        try:
            conn.execute("INSERT INTO users (name, email, password, is_admin) VALUES (?, ?, ?, ?)",
                         (name, email, hashed_password, is_admin))
            print("Test user added successfully.")
        except sqlite3.IntegrityError:
            print("Email already exists.")

if __name__ == '__main__':
    add_test_user()
