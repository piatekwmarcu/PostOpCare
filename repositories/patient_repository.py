from database.db import get_connection


def create_patient(
    user_id,
    first_name,
    last_name,
    age,
    gender,
    surgery_type,
    surgery_date,
    doctor_name
):
    """
    Dodaje nowego pacjenta do bazy danych.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO patients (
            user_id,
            first_name,
            last_name,
            age,
            gender,
            surgery_type,
            surgery_date,
            doctor_name
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_id,
        first_name,
        last_name,
        age,
        gender,
        surgery_type,
        surgery_date,
        doctor_name
    ))

    connection.commit()
    patient_id = cursor.lastrowid
    connection.close()

    return patient_id


def get_all_patients():
    """
    Pobiera wszystkich pacjentów z bazy danych.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT 
            id,
            user_id,
            first_name,
            last_name,
            age,
            gender,
            surgery_type,
            surgery_date,
            doctor_name,
            created_at
        FROM patients
        ORDER BY created_at DESC
    """)

    patients = cursor.fetchall()
    connection.close()

    return patients


def get_patient_by_id(patient_id):
    """
    Pobiera jednego pacjenta po ID.
    """

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT 
            id,
            user_id,
            first_name,
            last_name,
            age,
            gender,
            surgery_type,
            surgery_date,
            doctor_name,
            created_at
        FROM patients
        WHERE id = ?
    """, (patient_id,))

    patient = cursor.fetchone()
    connection.close()

    return patient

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