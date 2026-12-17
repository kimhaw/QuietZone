import sqlite3
from datetime import datetime

DB_NAME = "quietzone_wellbeing.db"


def create_table():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS checkins (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time_logged TEXT,
            sleep_hours REAL,
            stress INTEGER,
            mood INTEGER,
            score REAL
        )
    """)
    conn.commit()
    conn.close()


def calculate_score(sleep_hours, stress, mood):
    # NSF & AASM guidelines recommend 7–9 hours of sleep for healthy adults.
    # Optimal range (7–9 hrs) = full 40 points; <7 hrs scales up; >9 hrs deducts points.
    if 7 <= sleep_hours <= 9:
        sleep_points = 40
    elif sleep_hours < 7:
        sleep_points = (sleep_hours / 7) * 40
    else:  # sleep_hours > 9
        extra_hours = sleep_hours - 9
        sleep_points = max(0, 40 - (extra_hours * 5))

    stress_points = ((6 - stress) / 5) * 30
    mood_points = (mood / 5) * 30

    total = sleep_points + stress_points + mood_points
    return round(max(0, min(100, total)), 1)


def save_checkin(sleep_hours, stress, mood):
    score = calculate_score(sleep_hours, stress, mood)
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO checkins (time_logged, sleep_hours, stress, mood, score)
        VALUES (?, ?, ?, ?, ?)
    """, (now, sleep_hours, stress, mood, score))
    conn.commit()
    conn.close()

    print("Saved! Score:", score)


def show_history():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT time_logged, sleep_hours, stress, mood, score FROM checkins")
    rows = cursor.fetchall()
    conn.close()

    for time_logged, sleep_hours, stress, mood, score in rows:
        print(time_logged, "| Sleep:", sleep_hours, "| Stress:", stress, "| Mood:", mood, "| Score:", score)


def get_history():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT time_logged, sleep_hours, stress, mood, score, id FROM checkins")
    rows = cursor.fetchall()
    conn.close()
    return rows
def delete_checkin(checkin_id):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM checkins WHERE id = ?", (checkin_id,))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    create_table()
    save_checkin(sleep_hours=11, stress=1, mood=5)
    show_history()