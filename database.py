import sqlite3
import json
from datetime import datetime
from config import DB_PATH
from contextlib import closing

def connect():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn


# =========================
# =========================
def init_db():

    conn = connect()
    cur = conn.cursor()
    cur.execute("PRAGMA journal_mode = WAL;")

    cur.execute("""
    CREATE TABLE IF NOT EXISTS inside_people (
        person_id INTEGER PRIMARY KEY,
        entry_time TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS event_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_type TEXT NOT NULL,
        message TEXT NOT NULL,
        data TEXT,
        created_at TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS person_master (
        person_id INTEGER PRIMARY KEY AUTOINCREMENT,
        person_data TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """)

    cur.execute("""CREATE TABLE IF NOT EXISTS recognition_events (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        event_type TEXT NOT NULL,
        person_id INTEGER,
        track_id INTEGER,
        best_candidate_id INTEGER,
        total_score REAL,
        reid_similarity REAL,
        face_similarity REAL,
        color_score REAL,
        attribute_score REAL,
        time_score REAL,
        candidate_scores TEXT,
        created_at TEXT NOT NULL
    )""")
    conn.commit()
    conn.close()


# =========================
# =========================
def save_person(person):

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO person_master
        (person_data, created_at)
        VALUES (?, ?)
        """,
        (
            json.dumps(person, ensure_ascii=False),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
    )

    person_id = cur.lastrowid

    conn.commit()
    conn.close()

    return person_id


# =========================
# =========================
def load_all_persons():

    conn = connect()
    cur = conn.cursor()

    cur.execute("""
    SELECT person_id, person_data
    FROM person_master
    """)

    rows = cur.fetchall()

    conn.close()

    persons = []

    for row in rows:

        persons.append({
            "person_id": row[0],
            "person": json.loads(row[1])
        })

    return persons


# =========================
# =========================
def get_person(person_id):

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT person_data
        FROM person_master
        WHERE person_id=?
        """,
        (person_id,)
    )

    row = cur.fetchone()

    conn.close()

    if row is None:
        return None

    return json.loads(row[0])


# =========================
# =========================
def update_person(person_id, person):

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        UPDATE person_master
        SET person_data=?
        WHERE person_id=?
        """,
        (
            json.dumps(person, ensure_ascii=False),
            person_id
        )
    )

    conn.commit()
    conn.close()


# =========================
# =========================
def is_inside(person_id):

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT COUNT(*)
        FROM inside_people
        WHERE person_id=?
        """,
        (person_id,)
    )

    count = cur.fetchone()[0]

    conn.close()

    return count > 0


# =========================
# =========================
def enter_store(person_id):

    if is_inside(person_id):
        return

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO inside_people
        (person_id, entry_time)
        VALUES (?, ?)
        """,
        (
            person_id,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
    )

    conn.commit()
    conn.close()


# =========================
# =========================
def leave_store(person_id):

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        DELETE FROM inside_people
        WHERE person_id=?
        """,
        (person_id,)
    )

    conn.commit()
    conn.close()


# =========================
# =========================
def get_inside_people():

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        SELECT person_id, entry_time
        FROM inside_people
        """
    )

    rows = cur.fetchall()

    conn.close()

    people = []

    for row in rows:

        people.append({
            "person_id": row[0],
            "entry_time": row[1]
        })

    return people


# =========================
# =========================
def get_inside_persons_with_data():
    """Retrieve person_id and deserialized person data for all currently inside people in a single JOIN query."""
    with closing(connect()) as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT ip.person_id, pm.person_data
            FROM inside_people ip
            JOIN person_master pm ON ip.person_id = pm.person_id
            """
        )
        rows = cur.fetchall()

    results = []
    for pid, data_str in rows:
        try:
            results.append((pid, json.loads(data_str)))
        except (json.JSONDecodeError, TypeError):
            continue

    return results


# =========================
# =========================
def save_log(
    event_type,
    message,
    data=None
):

    conn = connect()
    cur = conn.cursor()

    cur.execute(
        """
        INSERT INTO event_logs
        (
            event_type,
            message,
            data,
            created_at
        )
        VALUES (?, ?, ?, ?)
        """,
        (
            event_type,
            message,
            json.dumps(
                data,
                ensure_ascii=False
            ) if data else None,
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        )
    )

    conn.commit()
    conn.close()

# Detailed, persistent audit log. Never store biometric vectors in this table.
def save_recognition_event(event_type, person_id=None, track_id=None,
                           best_candidate_id=None, scores=None, candidates=None):
    scores = scores or {}
    with closing(connect()) as conn, conn:
        conn.execute("""INSERT INTO recognition_events
        (event_type, person_id, track_id, best_candidate_id, total_score,
         reid_similarity, face_similarity, color_score, attribute_score,
         time_score, candidate_scores, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""", (
            event_type, person_id, track_id, best_candidate_id,
            scores.get('total_score'), scores.get('reid_similarity'),
            scores.get('face_similarity'), scores.get('color_score'),
            scores.get('attribute_score'), scores.get('time_score'),
            json.dumps(candidates or [], ensure_ascii=False),
            datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        ))
