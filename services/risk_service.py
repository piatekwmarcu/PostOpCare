def assess_risk(
    temperature: float,
    pain_level: int,
    wound_status: str,
    swelling: bool,
    redness: bool,
    discharge: bool,
    mood: str,
    alarm_symptoms: str
):
    """
    Automatyczna ocena ryzyka na podstawie dziennego wpisu pacjenta.
    Funkcja zwraca poziom ryzyka oraz rekomendację.
    """

    high_risk_reasons = []
    medium_risk_reasons = []

    wound_status_lower = wound_status.lower()
    mood_lower = mood.lower()
    alarm_symptoms_lower = alarm_symptoms.lower() if alarm_symptoms else ""

    # Reguły wysokiego ryzyka
    if temperature >= 38.0:
        high_risk_reasons.append("temperatura wynosi 38°C lub więcej")

    if pain_level >= 8:
        high_risk_reasons.append("poziom bólu jest bardzo wysoki")

    if discharge:
        high_risk_reasons.append("występuje wydzielina z rany")

    if "rop" in wound_status_lower:
        high_risk_reasons.append("opis rany sugeruje możliwą wydzielinę ropną")

    if "krwaw" in alarm_symptoms_lower:
        high_risk_reasons.append("zgłoszono krwawienie")

    if "dusz" in alarm_symptoms_lower:
        high_risk_reasons.append("zgłoszono duszność")

    if "omdlen" in alarm_symptoms_lower:
        high_risk_reasons.append("zgłoszono omdlenie")

    if "silny" in alarm_symptoms_lower:
        high_risk_reasons.append("zgłoszono silne objawy alarmowe")

    # Reguły średniego ryzyka
    if 37.5 <= temperature < 38.0:
        medium_risk_reasons.append("temperatura jest podwyższona")

    if 5 <= pain_level <= 7:
        medium_risk_reasons.append("poziom bólu jest umiarkowany")

    if swelling:
        medium_risk_reasons.append("występuje obrzęk")

    if redness:
        medium_risk_reasons.append("występuje zaczerwienienie")

    if "zaczerw" in wound_status_lower:
        medium_risk_reasons.append("opis rany wskazuje na zaczerwienienie")

    if "piec" in wound_status_lower:
        medium_risk_reasons.append("opis rany wskazuje na pieczenie lub podrażnienie")

    if mood_lower in ["średnie", "złe", "bardzo złe"]:
        medium_risk_reasons.append("pacjent zgłasza pogorszone samopoczucie")

    if high_risk_reasons:
        reasons_text = ", ".join(high_risk_reasons)
        recommendation = (
            f"Wysokie ryzyko: {reasons_text}. "
            "Zalecany pilny kontakt z lekarzem prowadzącym lub placówką medyczną."
        )
        return "Wysokie", recommendation

    if medium_risk_reasons:
        reasons_text = ", ".join(medium_risk_reasons)
        recommendation = (
            f"Średnie ryzyko: {reasons_text}. "
            "Zalecana obserwacja objawów i kontakt z lekarzem, jeśli objawy się nasilą."
        )
        return "Średnie", recommendation

    recommendation = (
        "Niskie ryzyko: nie wykryto istotnych objawów alarmowych. "
        "Zalecana dalsza codzienna obserwacja stanu zdrowia."
    )
    return "Niskie", recommendation


def get_risk_badge_html(risk_level: str):
    """
    Zwraca kolorową plakietkę HTML dla poziomu ryzyka.
    """

    if risk_level == "Niskie":
        return '<span class="badge badge-low">Niskie ryzyko</span>'

    if risk_level == "Średnie":
        return '<span class="badge badge-medium">Średnie ryzyko</span>'

    if risk_level == "Wysokie":
        return '<span class="badge badge-high">Wysokie ryzyko</span>'

    return '<span class="badge">Nieznane</span>'