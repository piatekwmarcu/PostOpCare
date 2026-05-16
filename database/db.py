import sqlite3
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "postopcare.db"


def get_connection():
    """
    Tworzy połączenie z bazą danych SQLite.
    Dzięki row_factory możemy później odczytywać dane jak słownik.
    """
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """
    Tworzy tabele w bazie danych, jeśli jeszcze nie istnieją.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('patient', 'doctor'))
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            surgery_type TEXT NOT NULL,
            surgery_date TEXT NOT NULL,
            doctor_name TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS checkups (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            checkup_date TEXT NOT NULL,
            temperature REAL NOT NULL,
            pain_level INTEGER NOT NULL,
            wound_status TEXT NOT NULL,
            swelling INTEGER NOT NULL,
            redness INTEGER NOT NULL,
            discharge INTEGER NOT NULL,
            mood TEXT NOT NULL,
            alarm_symptoms TEXT,
            comment TEXT,
            risk_level TEXT NOT NULL,
            recommendation TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            checkup_id INTEGER NOT NULL,
            patient_id INTEGER NOT NULL,
            risk_level TEXT NOT NULL,
            message TEXT NOT NULL,
            is_checked INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (checkup_id) REFERENCES checkups(id),
            FOREIGN KEY (patient_id) REFERENCES patients(id)
        )
    """)

        # Dodanie nowych kolumn do istniejącej tabeli alerts.
    # ALTER TABLE może wykonać się tylko raz, dlatego używamy try/except.
    try:
        cursor.execute("""
            ALTER TABLE alerts
            ADD COLUMN doctor_note TEXT
        """)
    except sqlite3.OperationalError:
        pass

    try:
        cursor.execute("""
            ALTER TABLE alerts
            ADD COLUMN checked_at TEXT
        """)
    except sqlite3.OperationalError:
        pass

    connection.commit()
    connection.close()


def seed_users():
    """
    Dodaje przykładowych użytkowników do logowania.
    Jeśli użytkownicy już istnieją, nie dodaje ich drugi raz.
    """

    connection = get_connection()
    cursor = connection.cursor()

    default_users = [
        ("doctor", "doctor123", "doctor"),
        ("patient", "patient123", "patient"),
    ]

    for username, password, role in default_users:
        cursor.execute("""
            INSERT OR IGNORE INTO users (username, password, role)
            VALUES (?, ?, ?)
        """, (username, password, role))

    connection.commit()
    connection.close()


def initialize_database():
    """
    Funkcja uruchamiana na starcie aplikacji.
    Tworzy tabele i dodaje domyślnych użytkowników.
    """
    init_db()
    seed_users()
    