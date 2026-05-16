from repositories.patient_repository import create_patient, get_all_patients, get_patient_by_id


def add_patient(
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
    Waliduje dane pacjenta i zapisuje pacjenta do bazy.
    """

    if not first_name or not last_name:
        raise ValueError("Imię i nazwisko pacjenta są wymagane.")

    if age <= 0:
        raise ValueError("Wiek pacjenta musi być większy od 0.")

    if not surgery_type:
        raise ValueError("Typ zabiegu jest wymagany.")

    if not doctor_name:
        raise ValueError("Imię i nazwisko lekarza prowadzącego są wymagane.")

    return create_patient(
        user_id=user_id,
        first_name=first_name,
        last_name=last_name,
        age=age,
        gender=gender,
        surgery_type=surgery_type,
        surgery_date=str(surgery_date),
        doctor_name=doctor_name
    )


def list_patients():
    """
    Zwraca listę wszystkich pacjentów.
    """

    return get_all_patients()


def get_patient(patient_id):
    """
    Zwraca jednego pacjenta.
    """

    return get_patient_by_id(patient_id)