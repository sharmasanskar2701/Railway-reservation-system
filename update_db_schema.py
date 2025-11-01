import sqlite3

def update_db_schema():
    conn = sqlite3.connect('railway.db')
    cursor = conn.cursor()

    # Check if columns exist, if not add them
    cursor.execute("PRAGMA table_info(bookings)")
    columns = [column[1] for column in cursor.fetchall()]

    if 'payment_status' not in columns:
        cursor.execute("ALTER TABLE bookings ADD COLUMN payment_status TEXT DEFAULT 'PENDING'")
        print("Added payment_status column")

    if 'payment_amount' not in columns:
        cursor.execute("ALTER TABLE bookings ADD COLUMN payment_amount REAL DEFAULT 0")
        print("Added payment_amount column")

    if 'payment_date' not in columns:
        cursor.execute("ALTER TABLE bookings ADD COLUMN payment_date TEXT")
        print("Added payment_date column")

    conn.commit()
    conn.close()
    print("Database schema updated successfully.")

if __name__ == '__main__':
    update_db_schema()
