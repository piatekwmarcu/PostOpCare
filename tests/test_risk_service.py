from services.risk_service import assess_risk


def test_low_risk_when_patient_has_normal_parameters():
    risk_level, recommendation = assess_risk(
        temperature=36.6,
        pain_level=2,
        wound_status="rana sucha, bez zaczerwienienia",
        swelling=False,
        redness=False,
        discharge=False,
        mood="Dobre",
        alarm_symptoms=""
    )

    assert risk_level == "Niskie"
    assert "Niskie ryzyko" in recommendation


def test_medium_risk_when_temperature_is_elevated():
    risk_level, recommendation = assess_risk(
        temperature=37.7,
        pain_level=3,
        wound_status="rana sucha",
        swelling=False,
        redness=False,
        discharge=False,
        mood="Dobre",
        alarm_symptoms=""
    )

    assert risk_level == "Średnie"
    assert "temperatura jest podwyższona" in recommendation


def test_high_risk_when_temperature_is_high():
    risk_level, recommendation = assess_risk(
        temperature=38.5,
        pain_level=3,
        wound_status="rana sucha",
        swelling=False,
        redness=False,
        discharge=False,
        mood="Dobre",
        alarm_symptoms=""
    )

    assert risk_level == "Wysokie"
    assert "temperatura wynosi 38°C lub więcej" in recommendation


def test_high_risk_when_pain_is_very_high():
    risk_level, recommendation = assess_risk(
        temperature=36.8,
        pain_level=8,
        wound_status="rana sucha",
        swelling=False,
        redness=False,
        discharge=False,
        mood="Dobre",
        alarm_symptoms=""
    )

    assert risk_level == "Wysokie"
    assert "poziom bólu jest bardzo wysoki" in recommendation


def test_high_risk_when_discharge_is_present():
    risk_level, recommendation = assess_risk(
        temperature=36.8,
        pain_level=3,
        wound_status="rana z wydzieliną",
        swelling=False,
        redness=False,
        discharge=True,
        mood="Średnie",
        alarm_symptoms=""
    )

    assert risk_level == "Wysokie"
    assert "występuje wydzielina z rany" in recommendation