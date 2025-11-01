import sqlite3
from datetime import datetime

DATABASE = 'railway.db'

def add_sample_payment_data():
    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()
    # Get all bookings with payment_status PENDING
    cursor.execute("""
        SELECT b.id, b.seats_booked, t.fare
        FROM bookings b
        JOIN trains t ON b.train_no = t.train_no
        WHERE b.payment_status = 'PENDING'
    """)
    bookings = cursor.fetchall()
    for booking in bookings:
        booking_id, seats_booked, fare = booking
        payment_amount = seats_booked * fare
        cursor.execute("""
            UPDATE bookings
            SET payment_status = 'PAID',
                payment_amount = ?,
                payment_date = ?
            WHERE id = ?
        """, (payment_amount, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), booking_id))
    conn.commit()
    conn.close()
    print("Sample payment data added to bookings.")

if __name__ == "__main__":
    add_sample_payment_data()
