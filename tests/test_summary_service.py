from services.summary_service import analyze_patient_trend, generate_patient_summary


def make_checkup(date, temperature, pain_level, risk_level):
    return {
        "checkup_date": date,
        "temperature": temperature,
        "pain_level": pain_level,
        "risk_level": risk_level,
        "swelling": 0,
        "redness": 0,
        "discharge": 0,
    }


def test_summary_for_empty_checkups():
    summary = generate_patient_summary([])

    assert summary["status"] == "Brak danych"
    assert summary["risk_level"] == "Brak"


def test_summary_detects_high_risk_entries():
    checkups = [
        make_checkup("2026-05-01", 36.7, 2, "Niskie"),
        make_checkup("2026-05-02", 38.4, 8, "Wysokie"),
    ]

    summary = generate_patient_summary(checkups)

    assert summary["risk_level"] == "Wysokie"
    assert summary["high_risk_count"] == 1


def test_trend_detects_worsening():
    checkups = [
        make_checkup("2026-05-01", 36.6, 2, "Niskie"),
        make_checkup("2026-05-02", 37.8, 6, "Średnie"),
        make_checkup("2026-05-03", 38.5, 8, "Wysokie"),
    ]

    trend = analyze_patient_trend(checkups)

    assert trend["trend"] == "Możliwe pogorszenie"
    assert trend["level"] == "high"


def test_trend_detects_improvement():
    checkups = [
        make_checkup("2026-05-01", 38.5, 8, "Wysokie"),
        make_checkup("2026-05-02", 37.5, 5, "Średnie"),
        make_checkup("2026-05-03", 36.8, 2, "Niskie"),
    ]

    trend = analyze_patient_trend(checkups)

    assert trend["trend"] == "Poprawa stanu"
    assert trend["level"] == "low"