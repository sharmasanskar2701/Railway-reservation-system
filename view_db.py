import sqlite3

def view_table(table_name):
    conn = sqlite3.connect('railway.db')
    cursor = conn.cursor()
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    for row in rows:
        print(row)
    conn.close()

if __name__ == '__main__':
    print("Users table:")
    view_table('users')
    print("\\nTrains table:")
    view_table('trains')
    print("\\nBookings table:")
    view_table('bookings')
    print("\\nSearches table:")
    view_table('searches')
