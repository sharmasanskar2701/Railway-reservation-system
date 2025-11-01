import sqlite3
import random
import string
from datetime import datetime

DATABASE = 'railway.db'

def add_sample_bookings():
    bookings = [
        (1, 101, 'Pushkar Singh', 2, '2025-09-14'),
        (1, 102, 'Sanskar Sharma', 1, '2025-09-15'),
        (2, 103, 'Pushkar Singh', 3, '2025-09-16'),
    ]
    with sqlite3.connect(DATABASE) as conn:
        for user_id, train_no, passenger_name, seats_booked, booking_date in bookings:
            booking_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            # Check seats
            train = conn.execute("SELECT seats_available FROM trains WHERE train_no = ?", (train_no,)).fetchone()
            if train and seats_booked <= train[0]:
                conn.execute("INSERT INTO bookings (id, user_id, train_no, passenger_name, booking_date, seats_booked, payment_status, payment_amount, payment_date) VALUES (?, ?, ?, ?, ?, ?, 'PENDING', 0, NULL)",
                             (booking_id, user_id, train_no, passenger_name, booking_date, seats_booked))
                conn.execute("UPDATE trains SET seats_available = seats_available - ? WHERE train_no = ?", (seats_booked, train_no))
        print("Sample bookings added to database.")

if __name__ == '__main__':
    add_sample_bookings()
