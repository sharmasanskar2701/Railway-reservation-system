import sqlite3

DATABASE = 'railway.db'

def add_sample_trains():
    trains = [
        (101, 'Express 1', 'Delhi', 'Mumbai', '2025-09-14', '08:00', '20:00', 100, 1500.0),
        (102, 'Superfast 2', 'Mumbai', 'Delhi', '2025-09-15', '09:00', '21:00', 80, 1600.0),
        (103, 'Express Kanpur', 'Delhi', 'Kanpur', '2025-09-16', '07:00', '15:00', 120, 800.0),
        (104, 'Rajdhani', 'Delhi', 'Kolkata', '2025-09-17', '16:00', '08:00', 50, 2500.0),
        (105, 'Shatabdi', 'Delhi', 'Chennai', '2025-09-18', '06:00', '22:00', 60, 3000.0)
    ]
    with sqlite3.connect(DATABASE) as conn:
        for train in trains:
            conn.execute("INSERT OR IGNORE INTO trains VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", train)
        print("Sample trains added to database.")

if __name__ == '__main__':
    add_sample_trains()
