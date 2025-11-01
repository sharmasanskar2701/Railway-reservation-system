import sqlite3
import hashlib

DATABASE = 'railway.db'

def add_user_manual():
    name = input("Enter name: ")
    email = input("Enter email: ")
    password = input("Enter password: ")
    is_admin = input("Is admin? (y/n): ").lower() == 'y'
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    with sqlite3.connect(DATABASE) as conn:
        try:
            conn.execute("INSERT INTO users (name, email, password, is_admin) VALUES (?, ?, ?, ?)",
                         (name, email, hashed_password, is_admin))
            print(f"User {name} added successfully.")
        except sqlite3.IntegrityError:
            print("Email already exists.")

if __name__ == '__main__':
    add_user_manual()
