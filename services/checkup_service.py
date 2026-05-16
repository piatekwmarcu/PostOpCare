from repositories.alert_repository import create_alert
from repositories.checkup_repository import (
    create_checkup,
    get_all_checkups,
    get_checkups_by_patient,
    get_latest_checkup_by_patient
)
from services.risk_service import assess_risk


def add_checkup(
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
    comment
):
    """
    Waliduje dzienny wpis, ocenia ryzyko, zapisuje wpis i tworzy alert.
    """

    if patient_id is None:
        raise ValueError("Wybierz pacjenta.")

    if temperature < 34 or temperature > 42:
        raise ValueError("Temperatura powinna być w zakresie od 34°C do 42°C.")

    if pain_level < 0 or pain_level > 10:
        raise ValueError("Poziom bólu musi być w zakresie od 0 do 10.")

    if not wound_status:
        raise ValueError("Opis stanu rany jest wymagany.")

    if not mood:
        raise ValueError("Samopoczucie jest wymagane.")

    risk_level, recommendation = assess_risk(
        temperature=temperature,
        pain_level=pain_level,
        wound_status=wound_status,
        swelling=swelling,
        redness=redness,
        discharge=discharge,
        mood=mood,
        alarm_symptoms=alarm_symptoms
    )

    checkup_id = create_checkup(
        patient_id=patient_id,
        checkup_date=str(checkup_date),
        temperature=temperature,
        pain_level=pain_level,
        wound_status=wound_status,
        swelling=swelling,
        redness=redness,
        discharge=discharge,
        mood=mood,
        alarm_symptoms=alarm_symptoms,
        comment=comment,
        risk_level=risk_level,
        recommendation=recommendation
    )

    if risk_level in ["Średnie", "Wysokie"]:
        create_alert(
            checkup_id=checkup_id,
            patient_id=patient_id,
            risk_level=risk_level,
            message=recommendation
        )

    return {
        "checkup_id": checkup_id,
        "risk_level": risk_level,
        "recommendation": recommendation
    }


def list_patient_checkups(patient_id):
    """
    Zwraca wpisy kontrolne wybranego pacjenta.
    """

    return get_checkups_by_patient(patient_id)


def list_all_checkups():
    """
    Zwraca wszystkie wpisy kontrolne.
    """

    return get_all_checkups()

def filter_checkups_by_date(checkups, start_date=None, end_date=None):
    """
    Filtruje wpisy kontrolne po zakresie dat.
    Przyjmuje listę wpisów z bazy i zwraca tylko te,
    których data mieści się w wybranym zakresie.
    """

    filtered_checkups = []

    for checkup in checkups:
        checkup_date = checkup["checkup_date"]

        if start_date is not None and checkup_date < str(start_date):
            continue

        if end_date is not None and checkup_date > str(end_date):
            continue

        filtered_checkups.append(checkup)

    return filtered_checkups

def get_latest_patient_checkup(patient_id):
    """
    Zwraca najnowszy wpis kontrolny pacjenta.
    """

    return get_latest_checkup_by_patient(patient_id)