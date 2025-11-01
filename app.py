from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import hashlib
import random
import string
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Change this to a secure key

DATABASE = 'railway.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# Add a function to create a test user if not exists
def create_test_user():
    import hashlib
    conn = get_db_connection()
    cursor = conn.cursor()
    email = 'testuser@example.com'
    password = 'testpassword'
    hashed = hashlib.sha256(password.encode()).hexdigest()
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    if not user:
        cursor.execute("INSERT INTO users (name, email, password, is_admin) VALUES (?, ?, ?, ?)",
                       ('Test User', email, hashed, False))
        conn.commit()
    conn.close()

# Call create_test_user on app startup
create_test_user()

def init_db():
    with sqlite3.connect(DATABASE) as conn:
        conn.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            is_admin BOOLEAN DEFAULT FALSE
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS trains (
            train_no INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            source TEXT NOT NULL,
            destination TEXT NOT NULL,
            journey_date TEXT NOT NULL,
            departure_time TEXT NOT NULL,
            arrival_time TEXT NOT NULL,
            seats_available INTEGER NOT NULL,
            fare REAL NOT NULL
        )''')
        conn.execute('''CREATE TABLE IF NOT EXISTS bookings (
            id TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            train_no INTEGER NOT NULL,
            passenger_name TEXT NOT NULL,
            booking_date TEXT NOT NULL,
            seats_booked INTEGER NOT NULL,
            status TEXT DEFAULT 'CONFIRMED',
            payment_status TEXT DEFAULT 'PENDING',
            payment_amount REAL DEFAULT 0,
            payment_date TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (train_no) REFERENCES trains(train_no)
        )''')
    print("Database initialized.")


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        hashed = hashlib.sha256(password.encode()).hexdigest()
        with sqlite3.connect(DATABASE) as conn:
            user = conn.execute("SELECT id, name, is_admin FROM users WHERE email = ? AND password = ?", (email, hashed)).fetchone()
        if user:
            session['user_id'] = user[0]
            session['user_name'] = user[1]
            session['is_admin'] = user[2]
            flash('Login successful')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid credentials')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        hashed = hashlib.sha256(password.encode()).hexdigest()
        try:
            with sqlite3.connect(DATABASE) as conn:
                conn.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)", (name, email, hashed))
            flash('Registration successful')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Email already exists')
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('dashboard.html')

@app.route("/search", methods=["GET", "POST"])
def search():
    if request.method == "POST":
        train_no = request.form.get("train_no")
        source = request.form.get("source")
        destination = request.form.get("destination")

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM trains WHERE train_no=? AND source=? AND destination=?", (train_no, source, destination))
        train = cursor.fetchone()
        conn.close()

        if train:
            return redirect(url_for('book', train_no=train['train_no']))
        else:
            flash("No train found with the given details.", "error")
            return render_template("search.html")

    return render_template("search.html")

@app.route('/book/<int:train_no>', methods=['GET', 'POST'])
def book(train_no):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    train = conn.execute("SELECT * FROM trains WHERE train_no = ?", (train_no,)).fetchone()
    conn.close()
    if not train:
        flash('Train not found')
        return redirect(url_for('search'))
    if request.method == 'POST':
        passenger_name = request.form['passenger_name']
        seats = int(request.form['seats'])
        if seats > train['seats_available']:
            flash('Not enough seats')
            return render_template('book.html', train=train)
        booking_id = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
        conn = get_db_connection()
        conn.execute("INSERT INTO bookings (id, user_id, train_no, passenger_name, booking_date, seats_booked) VALUES (?, ?, ?, ?, ?, ?)",
                     (booking_id, session['user_id'], train_no, passenger_name, datetime.now().strftime('%Y-%m-%d'), seats))
        conn.execute("UPDATE trains SET seats_available = seats_available - ? WHERE train_no = ?", (seats, train_no))
        conn.commit()
        conn.close()
        flash('Booking confirmed')
        return redirect(url_for('payment', booking_id=booking_id))
    return render_template('book.html', train=train)

@app.route('/my_bookings')
def my_bookings():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    bookings = conn.execute('''
        SELECT b.id as pnr, t.name as train_name, t.journey_date, b.passenger_name, b.seats_booked, b.status, b.payment_status, b.payment_amount, b.payment_date, b.id as booking_id
        FROM bookings b
        JOIN trains t ON b.train_no = t.train_no
        WHERE b.user_id = ?
        ORDER BY b.booking_date DESC
    ''', (session['user_id'],)).fetchall()
    conn.close()
    return render_template('my_booking.html', bookings=bookings)

@app.route('/cancel/<booking_id>')
def cancel(booking_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    booking = conn.execute("SELECT * FROM bookings WHERE id = ? AND user_id = ?", (booking_id, session['user_id'])).fetchone()
    if booking and booking['status'] != 'CANCELLED':
        conn.execute("UPDATE bookings SET status = 'CANCELLED' WHERE id = ?", (booking_id,))
        conn.execute("UPDATE trains SET seats_available = seats_available + ? WHERE train_no = ?", (booking['seats_booked'], booking['train_no']))
        conn.commit()
        flash('Booking cancelled')
    conn.close()
    return redirect(url_for('my_bookings'))

@app.route('/admin_panel')
def admin_panel():
    if 'user_id' not in session or not session.get('is_admin'):
        return redirect(url_for('login'))
    return render_template('admin.html')

@app.route('/payment/<booking_id>', methods=['GET', 'POST'])
def payment(booking_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        cardholder_name = request.form['cardholder_name']
        amount = float(request.form['amount'])
        payment_date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        conn = get_db_connection()
        conn.execute('''
            UPDATE bookings
            SET payment_status = ?, payment_amount = ?, payment_date = ?
            WHERE id = ?
        ''', ('PAID', amount, payment_date, booking_id))
        conn.commit()
        conn.close()
        flash(f'Payment successful for booking {booking_id}')
        return redirect(url_for('dashboard'))
    return render_template('payment.html', booking_id=booking_id)

if __name__ == "__main__":
    app.run(debug=True)
    