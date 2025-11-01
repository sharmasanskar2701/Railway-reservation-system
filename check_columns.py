import sqlite3

conn = sqlite3.connect('railway.db')
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(bookings)")
columns = cursor.fetchall()
print("Bookings table columns:")
for col in columns:
    print(col)
conn.close()
