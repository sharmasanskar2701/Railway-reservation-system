import sqlite3
import hashlib

DATABASE = 'railway.db'

def add_admin():
    with sqlite3.connect(DATABASE) as conn:
        conn.execute("INSERT OR IGNORE INTO users (name, email, password, is_admin) VALUES (?, ?, ?, ?)",
                     ('Admin', 'admin@example.com', hashlib.sha256('admin123'.encode()).hexdigest(), True))
        print("Admin user added.")

if __name__ == '__main__':
    add_admin()
