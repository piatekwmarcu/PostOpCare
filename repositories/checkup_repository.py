from database.db import get_connection


def create_checkup(
    patient_id,
    checkup_date,
    temperature,
    pain_level,
    wound_status,
    swelling,
    redness,
    discharge,
    mood,
    alarm_symptoms,
    comment,
    risk_level,
    recommendation
):
    """
    Dodaje dzienny wpis kontrolny do bazy danych.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO checkups (
            patient_id,
            checkup_date,
            temperature,
            pain_level,
            wound_status,
            swelling,
            redness,
            discharge,
            mood,
            alarm_symptoms,
            comment,
            risk_level,
            recommendation
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        patient_id,
        checkup_date,
        temperature,
        pain_level,
        wound_status,
        int(swelling),
        int(redness),
        int(discharge),
        mood,
        alarm_symptoms,
        comment,
        risk_level,
        recommendation
    ))

    connection.commit()
    checkup_id = cursor.lastrowid
    connection.close()

    return checkup_id


def get_checkups_by_patient(patient_id):
    """
    Pobiera wszystkie wpisy kontrolne wybranego pacjenta.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            patient_id,
            checkup_date,
            temperature,
            pain_level,
            wound_status,
            swelling,
            redness,
            discharge,
            mood,
            alarm_symptoms,
            comment,
            risk_level,
            recommendation,
            created_at
        FROM checkups
        WHERE patient_id = ?
        ORDER BY checkup_date DESC, created_at DESC
    """, (patient_id,))

    checkups = cursor.fetchall()
    connection.close()

    return checkups


def get_all_checkups():
    """
    Pobiera wszystkie wpisy kontrolne wszystkich pacjentów.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            checkups.id,
            checkups.patient_id,
            patients.first_name,
            patients.last_name,
            checkups.checkup_date,
            checkups.temperature,
            checkups.pain_level,
            checkups.wound_status,
            checkups.swelling,
            checkups.redness,
            checkups.discharge,
            checkups.mood,
            checkups.alarm_symptoms,
            checkups.comment,
            checkups.risk_level,
            checkups.recommendation,
            checkups.created_at
        FROM checkups
        JOIN patients ON checkups.patient_id = patients.id
        ORDER BY checkups.checkup_date DESC, checkups.created_at DESC
    """)

    checkups = cursor.fetchall()
    connection.close()

    return checkups

def get_latest_checkup_by_patient(patient_id):
    """
    Pobiera najnowszy wpis kontrolny dla wybranego pacjenta.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            id,
            patient_id,
            checkup_date,
            temperature,
            pain_level,
            wound_status,
            swelling,
            redness,
            discharge,
            mood,
            alarm_symptoms,
            comment,
            risk_level,
            recommendation,
            created_at
        FROM checkups
        WHERE patient_id = ?
        ORDER BY checkup_date DESC, created_at DESC
        LIMIT 1
    """, (patient_id,))

    checkup = cursor.fetchone()
    connection.close()

    return checkup