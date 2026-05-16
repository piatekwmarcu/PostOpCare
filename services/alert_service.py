from repositories.alert_repository import (
    count_high_risk_alerts,
    count_unchecked_alerts,
    get_all_alerts,
    mark_alert_as_checked
)


def list_alerts():
    """
    Zwraca wszystkie alerty.
    """

    return get_all_alerts()


def get_unchecked_alerts_count():
    """
    Zwraca liczbę niesprawdzonych alertów.
    """

    return count_unchecked_alerts()


def get_high_risk_alerts_count():
    """
    Zwraca liczbę alertów wysokiego ryzyka.
    """

    return count_high_risk_alerts()


def check_alert(alert_id, doctor_note):
    """
    Oznacza wybrany alert jako sprawdzony i zapisuje notatkę lekarza.
    """

    if alert_id is None:
        raise ValueError("Nie wybrano alertu.")

    if not doctor_note or not doctor_note.strip():
        raise ValueError("Przed oznaczeniem alertu jako sprawdzony wpisz notatkę lekarza.")

    mark_alert_as_checked(alert_id, doctor_note.strip())