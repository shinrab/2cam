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
    with closing(connect()) as conn, conn:
        conn.execute("PRAGMA journal_mode = WAL;")

        conn.execute("""
        CREATE TABLE IF NOT EXISTS inside_people (
            person_id INTEGER PRIMARY KEY,
            entry_time TEXT NOT NULL
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS event_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type TEXT NOT NULL,
            message TEXT NOT NULL,
            data TEXT,
            created_at TEXT NOT NULL
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS person_master (
            person_id INTEGER PRIMARY KEY AUTOINCREMENT,
            person_data TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """)

        conn.execute("""
        CREATE TABLE IF NOT EXISTS recognition_events (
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
        )
        """)


# =========================
# =========================
def save_person(person):
    with closing(connect()) as conn, conn:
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
        return cur.lastrowid


# =========================
# =========================
def load_all_persons():
    with closing(connect()) as conn:
        cur = conn.cursor()
        cur.execute("""
        SELECT person_id, person_data
        FROM person_master
        """)
        rows = cur.fetchall()

    persons = []
    for row in rows:
        try:
            persons.append({
                "person_id": row[0],
                "person": json.loads(row[1])
            })
        except (json.JSONDecodeError, TypeError):
            continue

    return persons


# =========================
# =========================
def get_person(person_id):
    with closing(connect()) as conn:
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

    if row is None:
        return None

    try:
        return json.loads(row[0])
    except (json.JSONDecodeError, TypeError):
        return None


# =========================
# =========================
def update_person(person_id, person):
    with closing(connect()) as conn, conn:
        conn.execute(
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


# =========================
# =========================
def is_inside(person_id):
    with closing(connect()) as conn:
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

    return count > 0


# =========================
# =========================
def enter_store(person_id):
    if is_inside(person_id):
        return

    with closing(connect()) as conn, conn:
        conn.execute(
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


# =========================
# =========================
def leave_store(person_id):
    with closing(connect()) as conn, conn:
        conn.execute(
            """
            DELETE FROM inside_people
            WHERE person_id=?
            """,
            (person_id,)
        )


# =========================
# =========================
def get_inside_people():
    with closing(connect()) as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT person_id, entry_time
            FROM inside_people
            """
        )
        rows = cur.fetchall()

    return [{"person_id": row[0], "entry_time": row[1]} for row in rows]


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
    with closing(connect()) as conn, conn:
        conn.execute(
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
