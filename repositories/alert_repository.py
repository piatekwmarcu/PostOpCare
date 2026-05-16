from database.db import get_connection


def create_alert(checkup_id, patient_id, risk_level, message):
    """
    Tworzy alert dla wpisu kontrolnego.
    Alert powstaje dla ryzyka średniego i wysokiego.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO alerts (
            checkup_id,
            patient_id,
            risk_level,
            message,
            is_checked
        )
        VALUES (?, ?, ?, ?, 0)
    """, (
        checkup_id,
        patient_id,
        risk_level,
        message
    ))

    connection.commit()
    alert_id = cursor.lastrowid
    connection.close()

    return alert_id


def get_all_alerts():
    """
    Pobiera wszystkie alerty.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            alerts.id,
            alerts.checkup_id,
            alerts.patient_id,
            patients.first_name,
            patients.last_name,
            alerts.risk_level,
            alerts.message,
            alerts.is_checked,
            alerts.doctor_note,
            alerts.checked_at,
            alerts.created_at
        FROM alerts
        JOIN patients ON alerts.patient_id = patients.id
        ORDER BY alerts.created_at DESC
    """)

    alerts = cursor.fetchall()
    connection.close()

    return alerts


def count_unchecked_alerts():
    """
    Zlicza niesprawdzone alerty.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*) as count
        FROM alerts
        WHERE is_checked = 0
    """)

    result = cursor.fetchone()
    connection.close()

    return result["count"]


def count_high_risk_alerts():
    """
    Zlicza niesprawdzone alerty wysokiego ryzyka.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT COUNT(*) as count
        FROM alerts
        WHERE risk_level = 'Wysokie'
        AND is_checked = 0
    """)

    result = cursor.fetchone()
    connection.close()

    return result["count"]

    """
    Oznacza alert jako sprawdzony przez lekarza.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE alerts
        SET is_checked = 1
        WHERE id = ?
    """, (alert_id,))

    connection.commit()
    connection.close()

def mark_alert_as_checked(alert_id, doctor_note):
    """
    Oznacza alert jako sprawdzony przez lekarza i zapisuje notatkę.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE alerts
        SET 
            is_checked = 1,
            doctor_note = ?,
            checked_at = CURRENT_TIMESTAMP
        WHERE id = ?
    """, (doctor_note, alert_id))

    connection.commit()
    connection.close()    