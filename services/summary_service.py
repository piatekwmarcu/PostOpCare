def generate_patient_summary(checkups):
    """
    Generuje automatyczne podsumowanie stanu pacjenta
    na podstawie listy dziennych wpisów kontrolnych.
    """

    if not checkups:
        return {
            "status": "Brak danych",
            "summary": "Brak wpisów kontrolnych dla wybranego pacjenta.",
            "recommendation": "Dodaj dzienne wpisy kontrolne, aby system mógł przygotować podsumowanie.",
            "risk_level": "Brak"
        }

    total_checkups = len(checkups)

    temperatures = [checkup["temperature"] for checkup in checkups]
    pain_levels = [checkup["pain_level"] for checkup in checkups]

    average_temperature = sum(temperatures) / len(temperatures)
    max_temperature = max(temperatures)

    average_pain = sum(pain_levels) / len(pain_levels)
    max_pain = max(pain_levels)

    high_risk_count = sum(1 for checkup in checkups if checkup["risk_level"] == "Wysokie")
    medium_risk_count = sum(1 for checkup in checkups if checkup["risk_level"] == "Średnie")
    low_risk_count = sum(1 for checkup in checkups if checkup["risk_level"] == "Niskie")

    swelling_count = sum(1 for checkup in checkups if checkup["swelling"])
    redness_count = sum(1 for checkup in checkups if checkup["redness"])
    discharge_count = sum(1 for checkup in checkups if checkup["discharge"])

    latest_checkup = checkups[0]
    latest_risk = latest_checkup["risk_level"]

    if high_risk_count > 0:
        general_status = "Wymaga pilnej uwagi"
        summary_risk = "Wysokie"
        recommendation = (
            "W analizowanym okresie pojawiły się wpisy wysokiego ryzyka. "
            "Zalecany jest pilny kontakt z lekarzem prowadzącym lub placówką medyczną."
        )

    elif medium_risk_count > 0:
        general_status = "Wymaga obserwacji"
        summary_risk = "Średnie"
        recommendation = (
            "W analizowanym okresie pojawiły się objawy wymagające obserwacji. "
            "Zalecane jest dalsze monitorowanie stanu pacjenta i kontakt z lekarzem, "
            "jeśli objawy będą się nasilać."
        )

    else:
        general_status = "Stabilny"
        summary_risk = "Niskie"
        recommendation = (
            "W analizowanym okresie nie wykryto istotnych objawów alarmowych. "
            "Zalecana jest dalsza codzienna obserwacja zgodnie z zaleceniami po zabiegu."
        )

    symptoms = []

    if max_temperature >= 38.0:
        symptoms.append("występowała gorączka")
    elif max_temperature >= 37.5:
        symptoms.append("występowała podwyższona temperatura")

    if max_pain >= 8:
        symptoms.append("odnotowano bardzo wysoki poziom bólu")
    elif max_pain >= 5:
        symptoms.append("odnotowano umiarkowany poziom bólu")

    if swelling_count > 0:
        symptoms.append("zgłaszano obrzęk")

    if redness_count > 0:
        symptoms.append("zgłaszano zaczerwienienie")

    if discharge_count > 0:
        symptoms.append("zgłaszano wydzielinę z rany")

    if symptoms:
        symptoms_text = ", ".join(symptoms)
    else:
        symptoms_text = "nie odnotowano istotnych objawów alarmowych"

    summary = (
        f"Przeanalizowano {total_checkups} wpisów kontrolnych. "
        f"Średnia temperatura wynosiła {average_temperature:.1f}°C, "
        f"a najwyższa odnotowana temperatura wynosiła {max_temperature:.1f}°C. "
        f"Średni poziom bólu wynosił {average_pain:.1f}/10, "
        f"a najwyższy poziom bólu wynosił {max_pain}/10. "
        f"W analizowanym okresie {symptoms_text}. "
        f"Liczba wpisów wysokiego ryzyka: {high_risk_count}, "
        f"średniego ryzyka: {medium_risk_count}, "
        f"niskiego ryzyka: {low_risk_count}. "
        f"Najnowszy wpis ma status: {latest_risk}."
    )

    return {
        "status": general_status,
        "summary": summary,
        "recommendation": recommendation,
        "risk_level": summary_risk,
        "total_checkups": total_checkups,
        "average_temperature": round(average_temperature, 1),
        "max_temperature": round(max_temperature, 1),
        "average_pain": round(average_pain, 1),
        "max_pain": max_pain,
        "high_risk_count": high_risk_count,
        "medium_risk_count": medium_risk_count,
        "low_risk_count": low_risk_count
    }

def analyze_patient_trend(checkups):
    """
    Analizuje trend stanu pacjenta na podstawie ostatnich wpisów kontrolnych.
    Zwraca informację, czy stan pacjenta się poprawia, jest stabilny,
    czy może się pogarszać.
    """

    if not checkups:
        return {
            "trend": "Brak danych",
            "description": "Brak wpisów kontrolnych do analizy trendu.",
            "level": "neutral"
        }

    if len(checkups) < 2:
        return {
            "trend": "Za mało danych",
            "description": "Do oceny trendu potrzebne są co najmniej dwa wpisy kontrolne.",
            "level": "neutral"
        }

    sorted_checkups = sorted(
        checkups,
        key=lambda checkup: checkup["checkup_date"]
    )

    recent_checkups = sorted_checkups[-3:]

    first = recent_checkups[0]
    last = recent_checkups[-1]

    temperature_change = last["temperature"] - first["temperature"]
    pain_change = last["pain_level"] - first["pain_level"]

    risk_score = {
        "Niskie": 1,
        "Średnie": 2,
        "Wysokie": 3
    }

    first_risk = risk_score.get(first["risk_level"], 0)
    last_risk = risk_score.get(last["risk_level"], 0)
    risk_change = last_risk - first_risk

    worsening_signals = 0
    improving_signals = 0

    if temperature_change >= 0.5:
        worsening_signals += 1
    elif temperature_change <= -0.5:
        improving_signals += 1

    if pain_change >= 2:
        worsening_signals += 1
    elif pain_change <= -2:
        improving_signals += 1

    if risk_change > 0:
        worsening_signals += 1
    elif risk_change < 0:
        improving_signals += 1

    if last["risk_level"] == "Wysokie":
        worsening_signals += 1

    if worsening_signals >= 2:
        return {
            "trend": "Możliwe pogorszenie",
            "description": (
                "W ostatnich wpisach zauważono niepokojący trend. "
                "Temperatura, poziom bólu lub poziom ryzyka mogą wskazywać na pogorszenie stanu pacjenta. "
                "Zalecana jest dokładniejsza obserwacja oraz kontakt z lekarzem, jeśli objawy się utrzymują lub nasilają."
            ),
            "level": "high"
        }

    if improving_signals >= 2 and last["risk_level"] != "Wysokie":
        return {
            "trend": "Poprawa stanu",
            "description": (
                "W ostatnich wpisach widoczna jest poprawa parametrów. "
                "Temperatura, poziom bólu lub poziom ryzyka zmniejszyły się względem wcześniejszych wpisów. "
                "Zalecana jest dalsza obserwacja zgodnie z zaleceniami po zabiegu."
            ),
            "level": "low"
        }

    return {
        "trend": "Stan stabilny",
        "description": (
            "Na podstawie ostatnich wpisów nie widać wyraźnego pogorszenia ani znaczącej poprawy. "
            "Parametry pacjenta pozostają względnie stabilne. Zalecane jest dalsze monitorowanie."
        ),
        "level": "medium"
    }