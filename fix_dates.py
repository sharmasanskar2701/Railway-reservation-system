import sqlite3
import re

def fix_journey_dates(db_path='railway.db'):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    trains = cursor.execute("SELECT train_no, journey_date FROM trains").fetchall()
    for train_no, journey_date in trains:
        # Accept MM-DD-YYYY or DD-MM-YYYY and convert to YYYY-MM-DD
        if re.match(r"^\d{2}-\d{2}-\d{4}$", journey_date):
            parts = journey_date.split('-')
            mm, dd, yyyy = parts
            if int(mm) > 12:
                dd, mm, yyyy = parts
            new_date = f"{yyyy}-{mm.zfill(2)}-{dd.zfill(2)}"
            print(f"Updating train_no {train_no}: {journey_date} -> {new_date}")
            cursor.execute("UPDATE trains SET journey_date = ? WHERE train_no = ?", (new_date, train_no))
    conn.commit()
    conn.close()
    print("Date format update complete.")

if __name__ == '__main__':
    fix_journey_dates()