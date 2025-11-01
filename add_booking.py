import sqlite3
import random
import string

DATABASE = 'railway.db'

def add_booking_manual():
    user_id = int(input("Enter user ID: "))
    train_no = int(input("Enter train number: "))
    passenger_name = input("Enter passenger name: ")
    seats_booked = int(input("Enter seats booked: "))
    booking_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    booking_date = '2023-09-01'  # or use current date
    with sqlite3.connect(DATABASE) as conn:
        # Check if train exists and has enough seats
        train = conn.execute("SELECT seats_available FROM trains WHERE train_no = ?", (train_no,)).fetchone()
        if not train:
            print("Train not found.")
            return
        if seats_booked > train[0]:
            print("Not enough seats available.")
            return
        # Insert booking with default payment status and amount
        conn.execute("INSERT INTO bookings (id, user_id, train_no, passenger_name, booking_date, seats_booked, payment_status, payment_amount, payment_date) VALUES (?, ?, ?, ?, ?, ?, 'PENDING', 0, NULL)",
                     (booking_id, user_id, train_no, passenger_name, booking_date, seats_booked))
        # Update seats
        conn.execute("UPDATE trains SET seats_available = seats_available - ? WHERE train_no = ?", (seats_booked, train_no))
        print(f"Booking {booking_id} added successfully.")

if __name__ == '__main__':
    add_booking_manual()
