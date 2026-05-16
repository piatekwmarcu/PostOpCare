from pathlib import Path

import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from pathlib import Path
from datetime import date, datetime

from database.db import initialize_database
from services.alert_service import (
    check_alert,
    get_high_risk_alerts_count,
    get_unchecked_alerts_count,
    list_alerts
)
from services.auth_service import login_user
from services.checkup_service import (
    add_checkup,
    filter_checkups_by_date,
    get_latest_patient_checkup,
    list_all_checkups,
    list_patient_checkups
)
from services.patient_service import add_patient, get_patient, list_patients
from services.risk_service import get_risk_badge_html
from services.summary_service import generate_patient_summary, analyze_patient_trend
from services.report_service import generate_patient_pdf_report


initialize_database()

st.set_page_config(
    page_title="PostOpCare",
    page_icon="🩺",
    layout="wide"
)


def load_css():
    css_path = Path("assets/style.css")
    if css_path.exists():
        with open(css_path, "r", encoding="utf-8") as file:
            st.markdown(f"<style>{file.read()}</style>", unsafe_allow_html=True)


def render_logo(width=240):
    logo_path = Path("assets/logo_postopcare.png")
    if logo_path.exists():
        st.image(str(logo_path), width=width)


def render_hero(title: str, subtitle: str):
    st.markdown(
        f"""
        <div class="hero-card">
            <h1>{title}</h1>
            <p>{subtitle}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_feature_cards():
    st.markdown(
        """
        <div class="feature-grid">
            <div class="feature-card">
                <div class="feature-icon">🩺</div>
                <div class="feature-title">Monitoring po zabiegu</div>
                <div class="feature-text">
                    Codzienne wpisy kontrolne pozwalają uporządkować informacje o stanie pacjenta.
                </div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">🚨</div>
                <div class="feature-title">Automatyczne alerty</div>
                <div class="feature-text">
                    System wykrywa objawy wymagające uwagi i generuje alerty dla lekarza.
                </div>
            </div>
            <div class="feature-card">
                <div class="feature-icon">📄</div>
                <div class="feature-title">Raport PDF</div>
                <div class="feature-text">
                    Aplikacja tworzy raport z historią wpisów, podsumowaniem i rekomendacją.
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_icon_stat(icon: str, label: str, value):
    st.markdown(
        f"""
        <div class="icon-stat">
            <div class="icon-stat-icon">{icon}</div>
            <div class="icon-stat-label">{label}</div>
            <div class="icon-stat-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_risk_explanation_cards():
    st.markdown(
        """
        <div class="custom-card risk-card-low">
            <div class="section-title">🟢 Niskie ryzyko</div>
            <div class="section-subtitle">
                Brak istotnych objawów alarmowych. Zalecana jest dalsza codzienna obserwacja.
            </div>
        </div>
        <div class="custom-card risk-card-medium">
            <div class="section-title">🟠 Średnie ryzyko</div>
            <div class="section-subtitle">
                Pojedyncze objawy wymagające obserwacji, np. podwyższona temperatura, umiarkowany ból lub obrzęk.
            </div>
        </div>
        <div class="custom-card risk-card-high">
            <div class="section-title">🔴 Wysokie ryzyko</div>
            <div class="section-subtitle">
                Objawy alarmowe, np. gorączka, bardzo silny ból, wydzielina z rany, duszność lub omdlenie.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def render_sidebar_header(user):
    render_logo(width=210)
    st.sidebar.markdown("---")
    st.sidebar.write(f"Zalogowano jako: **{user['username']}**")

    if user["role"] == "doctor":
        st.sidebar.caption("Rola: lekarz")
    else:
        st.sidebar.caption("Rola: pacjent")


def get_patient_options():
    patients = list_patients()
    options = {}

    for patient in patients:
        label = f"{patient['first_name']} {patient['last_name']} | {patient['surgery_type']} | ID: {patient['id']}"
        options[label] = patient["id"]

    return options


def calculate_days_after_surgery(surgery_date):
    """
    Oblicza liczbę dni od zabiegu.
    """

    try:
        surgery_date_obj = datetime.strptime(str(surgery_date), "%Y-%m-%d").date()
        today = date.today()
        days = (today - surgery_date_obj).days

        if days < 0:
            return "Zabieg zaplanowany"

        if days == 0:
            return "Dzień zabiegu"

        return f"{days} dni"

    except ValueError:
        return "Brak danych"


def get_patient_alerts(patient_id):
    """
    Zwraca alerty przypisane do konkretnego pacjenta.
    """

    alerts = list_alerts()

    return [
        alert for alert in alerts
        if alert["patient_id"] == patient_id
    ]


def show_latest_checkup_card(latest_checkup):
    """
    Wyświetla kartę z najnowszym wpisem kontrolnym pacjenta.
    """

    if latest_checkup is None:
        st.markdown(
            """
            <div class="custom-card">
                <div class="section-title">Ostatni wpis kontrolny</div>
                <div class="section-subtitle">
                    Pacjent nie ma jeszcze żadnego wpisu kontrolnego.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        return

    badge_html = get_risk_badge_html(latest_checkup["risk_level"])

    st.markdown(
        f"""
        <div class="custom-card">
            <div class="section-title">🧾 Ostatni wpis kontrolny</div>
            <div class="section-subtitle">
                Data wpisu: {latest_checkup["checkup_date"]}
            </div>
            {badge_html}
            <p style="margin-top: 16px; color: #2b1726; line-height: 1.6;">
                <b>Temperatura:</b> {latest_checkup["temperature"]}°C<br>
                <b>Poziom bólu:</b> {latest_checkup["pain_level"]}/10<br>
                <b>Stan rany:</b> {latest_checkup["wound_status"]}<br>
                <b>Samopoczucie:</b> {latest_checkup["mood"]}
            </p>
            <p style="margin-top: 10px; color: #541f3f; font-weight: 800; line-height: 1.6;">
                {latest_checkup["recommendation"]}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_patient_alerts_preview(patient_id):
    """
    Wyświetla skrócony podgląd alertów konkretnego pacjenta.
    """

    alerts = get_patient_alerts(patient_id)

    if not alerts:
        st.markdown(
            """
            <div class="custom-card">
                <div class="section-title">Alerty pacjenta</div>
                <div class="section-subtitle">
                    Brak alertów dla wybranego pacjenta.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        return

    unchecked_count = sum(1 for alert in alerts if alert["is_checked"] == 0)
    checked_count = sum(1 for alert in alerts if alert["is_checked"] == 1)
    high_count = sum(1 for alert in alerts if alert["risk_level"] == "Wysokie")

    col1, col2, col3 = st.columns(3)

    with col1:
        render_icon_stat("⏳", "Alerty do sprawdzenia", unchecked_count)

    with col2:
        render_icon_stat("✅", "Alerty sprawdzone", checked_count)

    with col3:
        render_icon_stat("🔴", "Alerty wysokiego ryzyka", high_count)

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Ostatnie alerty pacjenta</div>
            <div class="section-subtitle">
                Poniżej widoczne są najnowsze alerty przypisane do wybranego pacjenta.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    for alert in alerts[:3]:
        badge_html = get_risk_badge_html(alert["risk_level"])
        status_label = get_alert_status_label(alert["is_checked"])

        if alert["risk_level"] == "Wysokie":
            card_class = "alert-card alert-card-high"
        else:
            card_class = "alert-card alert-card-medium"

        st.markdown(
            f"""
            <div class="{card_class}">
                <div class="section-title">Alert ID: {alert["id"]}</div>
                <div class="section-subtitle">
                    Data utworzenia: {alert["created_at"]} | Status: {status_label}
                </div>
                {badge_html}
                <p style="margin-top: 12px; color: #2b1726; line-height: 1.55;">
                    {alert["message"]}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


def show_patient_profile():
    render_hero(
        "Profil pacjenta",
        "Szczegółowy widok pacjenta z danymi zabiegu, ostatnim wpisem, ryzykiem, trendem i alertami."
    )

    patient_options = get_patient_options()

    if not patient_options:
        st.warning("Brak pacjentów w systemie.")
        return

    selected_patient = st.selectbox(
        "Wybierz pacjenta",
        list(patient_options.keys()),
        key="patient_profile_select"
    )

    patient_id = patient_options[selected_patient]
    patient = get_patient(patient_id)

    checkups = list_patient_checkups(patient_id)
    latest_checkup = get_latest_patient_checkup(patient_id)
    days_after_surgery = calculate_days_after_surgery(patient["surgery_date"])

    st.markdown(
        f"""
        <div class="custom-card">
            <div class="section-title">👤 {patient["first_name"]} {patient["last_name"]}</div>
            <div class="section-subtitle">
                Profil pacjenta zapisany w systemie PostOpCare.
            </div>
            <p style="margin-top: 12px; color: #2b1726; line-height: 1.7;">
                <b>Wiek:</b> {patient["age"]} lat<br>
                <b>Płeć:</b> {patient["gender"]}<br>
                <b>Typ zabiegu:</b> {patient["surgery_type"]}<br>
                <b>Data zabiegu:</b> {patient["surgery_date"]}<br>
                <b>Dni od zabiegu:</b> {days_after_surgery}<br>
                <b>Lekarz prowadzący:</b> {patient["doctor_name"]}<br>
                <b>ID pacjenta:</b> {patient["id"]}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    total_checkups = len(checkups)
    patient_alerts = get_patient_alerts(patient_id)
    unchecked_alerts = sum(1 for alert in patient_alerts if alert["is_checked"] == 0)

    if latest_checkup is not None:
        latest_risk = latest_checkup["risk_level"]
    else:
        latest_risk = "Brak"

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        render_icon_stat("📋", "Liczba wpisów", total_checkups)

    with col2:
        render_icon_stat("🚨", "Alerty pacjenta", len(patient_alerts))

    with col3:
        render_icon_stat("⏳", "Do sprawdzenia", unchecked_alerts)

    with col4:
        render_icon_stat("🩺", "Ostatnie ryzyko", latest_risk)

    show_latest_checkup_card(latest_checkup)

    if checkups:
        show_patient_summary_card(checkups)
        show_patient_trend_card(checkups)
        show_checkup_chart_stats(checkups)
        show_checkup_charts(checkups)

        df = build_checkups_dataframe(checkups)

        if "Pacjent" in df.columns:
            df = df.drop(columns=["Pacjent"])

        st.markdown(
            """
            <div class="custom-card">
                <div class="section-title">Historia wpisów pacjenta</div>
                <div class="section-subtitle">
                    Pełna lista dziennych wpisów kontrolnych wybranego pacjenta.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.dataframe(df, use_container_width=True)
    else:
        st.info("Pacjent nie ma jeszcze wpisów kontrolnych.")

    show_patient_alerts_preview(patient_id)


def get_risk_label_html(risk_level: str):
    """
    Zwraca kolorową etykietę ryzyka do tabeli historii.
    """

    if risk_level == "Niskie":
        return "🟢 Niskie"

    if risk_level == "Średnie":
        return "🟠 Średnie"

    if risk_level == "Wysokie":
        return "🔴 Wysokie"

    return risk_level


def get_alert_status_label(is_checked):
    """
    Zwraca tekstowy status alertu.
    """

    if is_checked:
        return "✅ Sprawdzony"

    return "⏳ Do sprawdzenia"


def build_checkups_dataframe(checkups):
    """
    Tworzy DataFrame z listy wpisów kontrolnych.
    """

    data = []

    for checkup in checkups:
        patient_name = ""

        if "first_name" in checkup.keys() and "last_name" in checkup.keys():
            patient_name = f"{checkup['first_name']} {checkup['last_name']}"

        data.append({
            "ID wpisu": checkup["id"],
            "Pacjent": patient_name,
            "Data": checkup["checkup_date"],
            "Temperatura [°C]": checkup["temperature"],
            "Ból 0–10": checkup["pain_level"],
            "Stan rany": checkup["wound_status"],
            "Obrzęk": "Tak" if checkup["swelling"] else "Nie",
            "Zaczerwienienie": "Tak" if checkup["redness"] else "Nie",
            "Wydzielina": "Tak" if checkup["discharge"] else "Nie",
            "Samopoczucie": checkup["mood"],
            "Ryzyko": get_risk_label_html(checkup["risk_level"]),
            "Rekomendacja": checkup["recommendation"],
            "Komentarz": checkup["comment"] if checkup["comment"] else ""
        })

    return pd.DataFrame(data)


def calculate_patient_priority(patient):
    """
    Oblicza priorytet pacjenta na podstawie najnowszego wpisu kontrolnego.
    Im wyższy wynik, tym bardziej pacjent wymaga uwagi.
    """

    latest_checkup = get_latest_patient_checkup(patient["id"])

    if latest_checkup is None:
        return {
            "patient": patient,
            "latest_checkup": None,
            "score": 0,
            "priority_label": "Brak wpisów",
            "risk_level": "Brak",
            "reason": "Pacjent nie ma jeszcze dziennych wpisów kontrolnych."
        }

    score = 0
    reasons = []

    risk_level = latest_checkup["risk_level"]

    if risk_level == "Wysokie":
        score += 100
        reasons.append("najnowszy wpis ma wysokie ryzyko")
    elif risk_level == "Średnie":
        score += 50
        reasons.append("najnowszy wpis ma średnie ryzyko")
    elif risk_level == "Niskie":
        score += 10

    if latest_checkup["temperature"] >= 38.0:
        score += 30
        reasons.append("temperatura wynosi 38°C lub więcej")
    elif latest_checkup["temperature"] >= 37.5:
        score += 15
        reasons.append("temperatura jest podwyższona")

    if latest_checkup["pain_level"] >= 8:
        score += 30
        reasons.append("bardzo wysoki poziom bólu")
    elif latest_checkup["pain_level"] >= 5:
        score += 15
        reasons.append("umiarkowany poziom bólu")

    if latest_checkup["discharge"]:
        score += 25
        reasons.append("występuje wydzielina z rany")

    if latest_checkup["swelling"]:
        score += 10
        reasons.append("występuje obrzęk")

    if latest_checkup["redness"]:
        score += 10
        reasons.append("występuje zaczerwienienie")

    if score >= 100:
        priority_label = "Pilna uwaga"
    elif score >= 50:
        priority_label = "Wymaga obserwacji"
    elif score > 0:
        priority_label = "Stabilny"
    else:
        priority_label = "Brak danych"

    if reasons:
        reason = ", ".join(reasons)
    else:
        reason = "brak istotnych objawów alarmowych"

    return {
        "patient": patient,
        "latest_checkup": latest_checkup,
        "score": score,
        "priority_label": priority_label,
        "risk_level": risk_level,
        "reason": reason
    }


def show_priority_patients_section():
    """
    Wyświetla ranking pacjentów wymagających uwagi lekarza.
    """

    ranking = get_patients_priority_ranking()

    if not ranking:
        st.info("Brak pacjentów w systemie.")
        return

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Pacjenci wymagający uwagi</div>
            <div class="section-subtitle">
                Ranking tworzony jest na podstawie najnowszego wpisu kontrolnego, poziomu ryzyka, temperatury, bólu oraz objawów alarmowych.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    top_patients = ranking[:5]

    for index, item in enumerate(top_patients, start=1):
        patient = item["patient"]
        latest_checkup = item["latest_checkup"]

        if item["risk_level"] == "Wysokie":
            card_class = "risk-card-high"
            icon = "🔴"
        elif item["risk_level"] == "Średnie":
            card_class = "risk-card-medium"
            icon = "🟠"
        elif item["risk_level"] == "Niskie":
            card_class = "risk-card-low"
            icon = "🟢"
        else:
            card_class = ""
            icon = "⚪"

        if latest_checkup is None:
            details = "Brak wpisów kontrolnych."
        else:
            details = (
                f"Data wpisu: {latest_checkup['checkup_date']} | "
                f"Temperatura: {latest_checkup['temperature']}°C | "
                f"Ból: {latest_checkup['pain_level']}/10"
            )

        st.markdown(
            f"""
            <div class="custom-card {card_class}">
                <div class="section-title">
                    {index}. {icon} {patient["first_name"]} {patient["last_name"]} — {item["priority_label"]}
                </div>
                <div class="section-subtitle">
                    {details}
                </div>
                <p style="margin-top: 10px; color: #2b1726; line-height: 1.55;">
                    <b>Powód:</b> {item["reason"]}
                </p>
                <p class="muted-note">
                    Wynik priorytetu: {item["score"]}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


def show_risk_distribution_section():
    """
    Pokazuje rozkład najnowszych statusów ryzyka pacjentów.
    """

    ranking = get_patients_priority_ranking()

    low_count = sum(1 for item in ranking if item["risk_level"] == "Niskie")
    medium_count = sum(1 for item in ranking if item["risk_level"] == "Średnie")
    high_count = sum(1 for item in ranking if item["risk_level"] == "Wysokie")
    no_data_count = sum(1 for item in ranking if item["risk_level"] == "Brak")

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Rozkład aktualnego ryzyka</div>
            <div class="section-subtitle">
                Zestawienie pokazuje najnowszy poziom ryzyka przypisany do pacjentów.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        render_icon_stat("🟢", "Niskie ryzyko", low_count)

    with col2:
        render_icon_stat("🟠", "Średnie ryzyko", medium_count)

    with col3:
        render_icon_stat("🔴", "Wysokie ryzyko", high_count)

    with col4:
        render_icon_stat("⚪", "Brak wpisów", no_data_count)


def show_latest_alerts_section():
    """
    Wyświetla ostatnie alerty na dashboardzie lekarza.
    """

    alerts = list_alerts()

    if not alerts:
        st.markdown(
            """
            <div class="custom-card">
                <div class="section-title">Ostatnie alerty</div>
                <div class="section-subtitle">
                    Brak alertów w systemie.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        return

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Ostatnie alerty</div>
            <div class="section-subtitle">
                Najnowsze alerty wygenerowane przez system.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    latest_alerts = alerts[:3]

    for alert in latest_alerts:
        if alert["risk_level"] == "Wysokie":
            card_class = "alert-card alert-card-high"
            icon = "🔴"
        else:
            card_class = "alert-card alert-card-medium"
            icon = "🟠"

        status = "✅ Sprawdzony" if alert["is_checked"] else "⏳ Do sprawdzenia"

        st.markdown(
            f"""
            <div class="{card_class}">
                <div class="section-title">
                    {icon} {alert["first_name"]} {alert["last_name"]} — {alert["risk_level"]} ryzyko
                </div>
                <div class="section-subtitle">
                    Data alertu: {alert["created_at"]} | Status: {status}
                </div>
                <p style="margin-top: 10px; color: #2b1726; line-height: 1.55;">
                    {alert["message"]}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )


def get_patients_priority_ranking():
    """
    Tworzy ranking pacjentów wymagających uwagi.
    """

    patients = list_patients()
    ranking = []

    for patient in patients:
        ranking.append(calculate_patient_priority(patient))

    ranking = sorted(
        ranking,
        key=lambda item: item["score"],
        reverse=True
    )

    return ranking


def show_patient_summary_card(checkups):
    """
    Wyświetla automatyczne podsumowanie stanu pacjenta.
    """

    summary = generate_patient_summary(checkups)

    risk_level = summary["risk_level"]

    if risk_level in ["Niskie", "Średnie", "Wysokie"]:
        badge_html = get_risk_badge_html(risk_level)
    else:
        badge_html = '<span class="badge">Brak danych</span>'

    st.markdown(
        f"""
        <div class="custom-card">
            <div class="section-title">Automatyczne podsumowanie stanu pacjenta</div>
            <div class="section-subtitle">
                Status ogólny: <b>{summary["status"]}</b>
            </div>
            {badge_html}
            <p style="margin-top: 16px; color: #2b1726; line-height: 1.65;">
                {summary["summary"]}
            </p>
            <p style="margin-top: 12px; color: #541f3f; font-weight: 800; line-height: 1.65;">
                {summary["recommendation"]}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if summary["risk_level"] != "Brak":
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Liczba wpisów", summary["total_checkups"])

        with col2:
            st.metric("Śr. temperatura", f'{summary["average_temperature"]}°C')

        with col3:
            st.metric("Śr. ból", f'{summary["average_pain"]}/10')

        with col4:
            st.metric("Wysokie ryzyko", summary["high_risk_count"])


def show_patient_trend_card(checkups):
    """
    Wyświetla kartę z automatyczną analizą trendu stanu pacjenta.
    """

    trend = analyze_patient_trend(checkups)

    if trend["level"] == "low":
        card_class = "risk-card-low"
        icon = "📈"
    elif trend["level"] == "medium":
        card_class = "risk-card-medium"
        icon = "➖"
    elif trend["level"] == "high":
        card_class = "risk-card-high"
        icon = "📉"
    else:
        card_class = ""
        icon = "ℹ️"

    st.markdown(
        f"""
        <div class="custom-card {card_class}">
            <div class="section-title">{icon} Trend stanu pacjenta: {trend["trend"]}</div>
            <div class="section-subtitle">
                Automatyczna analiza ostatnich wpisów kontrolnych.
            </div>
            <p style="margin-top: 12px; color: #2b1726; line-height: 1.65;">
                {trend["description"]}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_checkup_charts(checkups):
    """
    Wyświetla wykres temperatury i poziomu bólu na podstawie wpisów kontrolnych.
    """

    if not checkups:
        st.info("Brak danych do wyświetlenia wykresów.")
        return

    data = []

    for checkup in checkups:
        data.append({
            "Data": checkup["checkup_date"],
            "Temperatura": checkup["temperature"],
            "Ból": checkup["pain_level"],
            "Ryzyko": checkup["risk_level"]
        })

    df = pd.DataFrame(data)
    df["Data"] = pd.to_datetime(df["Data"])
    df = df.sort_values("Data")

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Wizualizacja parametrów pacjenta</div>
            <div class="section-subtitle">
                Wykresy pokazują zmiany temperatury oraz poziomu bólu w czasie.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.plot(df["Data"], df["Temperatura"], marker="o")
        ax.axhline(y=38.0, linestyle="--", linewidth=1)
        ax.set_title("Temperatura w czasie")
        ax.set_xlabel("Data")
        ax.set_ylabel("Temperatura [°C]")
        ax.tick_params(axis="x", rotation=30)
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)

    with col2:
        fig, ax = plt.subplots(figsize=(6, 3.5))
        ax.plot(df["Data"], df["Ból"], marker="o")
        ax.axhline(y=8, linestyle="--", linewidth=1)
        ax.set_title("Poziom bólu w czasie")
        ax.set_xlabel("Data")
        ax.set_ylabel("Ból [0–10]")
        ax.set_ylim(0, 10)
        ax.tick_params(axis="x", rotation=30)
        ax.grid(True, alpha=0.3)
        st.pyplot(fig)


def show_checkup_chart_stats(checkups):
    """
    Wyświetla podstawowe statystyki dla temperatury i bólu.
    """

    if not checkups:
        return

    temperatures = [checkup["temperature"] for checkup in checkups]
    pain_levels = [checkup["pain_level"] for checkup in checkups]

    avg_temperature = sum(temperatures) / len(temperatures)
    max_temperature = max(temperatures)

    avg_pain = sum(pain_levels) / len(pain_levels)
    max_pain = max(pain_levels)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        render_icon_stat("🌡️", "Śr. temperatura", f"{avg_temperature:.1f}°C")

    with col2:
        render_icon_stat("🔥", "Najwyższa temperatura", f"{max_temperature:.1f}°C")

    with col3:
        render_icon_stat("💢", "Śr. poziom bólu", f"{avg_pain:.1f}/10")

    with col4:
        render_icon_stat("🚨", "Najwyższy ból", f"{max_pain}/10")


def show_login_page():
    col_logo, col_empty = st.columns([1, 3])

    with col_logo:
        render_logo(width=260)

    render_hero(
        "PostOpCare",
        "Nowoczesny system monitorowania pacjenta po zabiegu chirurgicznym — z oceną ryzyka, alertami, historią wpisów i raportem PDF."
    )

    render_feature_cards()

    col1, col2 = st.columns([1.05, 0.95])

    with col1:
        st.markdown(
            """
            <div class="login-wrapper">
                <div class="section-title">Logowanie do systemu</div>
                <div class="section-subtitle">
                    Wybierz konto testowe lekarza lub pacjenta i przejdź do odpowiedniego panelu aplikacji.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        with st.form("login_form"):
            username = st.text_input("Login")
            password = st.text_input("Hasło", type="password")
            submitted = st.form_submit_button("Zaloguj")

            if submitted:
                user = login_user(username, password)

                if user is None:
                    st.error("Nieprawidłowy login lub hasło.")
                else:
                    st.session_state["user"] = user
                    st.success("Zalogowano poprawnie.")
                    st.rerun()

    with col2:
        st.markdown(
            """
            <div class="login-hint">
                <h3 style="margin-top: 0; color: #541f3f;">Dane testowe</h3>
                <p><b>👨‍⚕️ Lekarz</b><br>login: doctor<br>hasło: doctor123</p>
                <p><b>🧑‍🦱 Pacjent</b><br>login: patient<br>hasło: patient123</p>
                <hr>
                <p>
                    System rozpoznaje rolę użytkownika i wyświetla inne funkcje dla lekarza oraz pacjenta.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

    render_risk_explanation_cards()


def risk_badge_placeholder():
    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Status ryzyka</div>
            <div class="section-subtitle">
                Kolorowe oznaczenia ryzyka pojawią się po dodaniu dziennych wpisów kontrolnych.
            </div>
            <span class="badge badge-low">Niskie</span>
            <span class="badge badge-medium">Średnie</span>
            <span class="badge badge-high">Wysokie</span>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_add_checkup_form():
    render_hero(
        "Dodaj dzienny wpis",
        "Uzupełnij codzienną kontrolę stanu pacjenta. System automatycznie oceni poziom ryzyka."
    )

    patient_options = get_patient_options()

    if not patient_options:
        st.warning("Najpierw dodaj pacjenta w panelu lekarza.")
        return

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Formularz kontroli pooperacyjnej</div>
            <div class="section-subtitle">
                Wpis obejmuje temperaturę, poziom bólu, stan rany, objawy alarmowe oraz samopoczucie pacjenta.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form("add_checkup_form"):
        selected_patient = st.selectbox(
            "Wybierz pacjenta",
            list(patient_options.keys())
        )

        patient_id = patient_options[selected_patient]

        col1, col2 = st.columns(2)

        with col1:
            checkup_date = st.date_input("Data wpisu")
            temperature = st.number_input(
                "Temperatura ciała [°C]",
                min_value=34.0,
                max_value=42.0,
                value=36.6,
                step=0.1
            )
            pain_level = st.slider(
                "Poziom bólu 0–10",
                min_value=0,
                max_value=10,
                value=2
            )
            mood = st.selectbox(
                "Samopoczucie",
                ["Dobre", "Średnie", "Złe", "Bardzo złe"]
            )

        with col2:
            wound_status = st.text_area(
                "Opis stanu rany",
                placeholder="np. rana sucha, lekko zaczerwieniona, bolesna przy dotyku"
            )
            swelling = st.checkbox("Obrzęk")
            redness = st.checkbox("Zaczerwienienie")
            discharge = st.checkbox("Wydzielina z rany")

        alarm_symptoms = st.text_area(
            "Objawy alarmowe",
            placeholder="np. duszność, krwawienie, omdlenie, silny ból, dreszcze"
        )

        comment = st.text_area(
            "Komentarz pacjenta",
            placeholder="Dodatkowe informacje, które pacjent chce przekazać lekarzowi"
        )

        submitted = st.form_submit_button("Zapisz wpis i oceń ryzyko")

        if submitted:
            try:
                result = add_checkup(
                    patient_id=patient_id,
                    checkup_date=checkup_date,
                    temperature=temperature,
                    pain_level=pain_level,
                    wound_status=wound_status,
                    swelling=swelling,
                    redness=redness,
                    discharge=discharge,
                    mood=mood,
                    alarm_symptoms=alarm_symptoms,
                    comment=comment
                )

                st.success("Wpis został zapisany poprawnie.")

                badge_html = get_risk_badge_html(result["risk_level"])

                st.markdown(
                    f"""
                    <div class="custom-card">
                        <div class="section-title">Wynik automatycznej oceny</div>
                        <div class="section-subtitle">System przeanalizował wpis i przypisał poziom ryzyka.</div>
                        {badge_html}
                        <p style="margin-top: 16px; color: #2b1726;">
                            {result["recommendation"]}
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

            except ValueError as error:
                st.error(str(error))


def show_patient_panel():
    user = st.session_state["user"]

    with st.sidebar:
        render_sidebar_header(user)
        page = st.radio(
            "Menu pacjenta",
            [
                "Panel główny",
                "Dodaj dzienny wpis",
                "Moja historia",
                "Mój raport"
            ]
        )

        if st.button("Wyloguj"):
            st.session_state.pop("user", None)
            st.rerun()

    if page == "Panel główny":
        render_hero(
            "Panel pacjenta",
            "Dodawaj codzienne wpisy kontrolne i monitoruj swój stan po zabiegu."
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Dzisiejszy wpis", "Dostępny")

        with col2:
            st.metric("Ostatni status", "-")

        with col3:
            st.metric("Alerty", get_unchecked_alerts_count())

        risk_badge_placeholder()

    elif page == "Dodaj dzienny wpis":
        show_add_checkup_form()

    elif page == "Moja historia":
        show_patient_checkups_history()

    elif page == "Mój raport":
        show_pdf_report_panel() 


def show_add_patient_form():
    render_hero(
        "Dodaj pacjenta",
        "Uzupełnij dane pacjenta oraz informacje dotyczące wykonanego zabiegu."
    )

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Dane pacjenta</div>
            <div class="section-subtitle">
                Formularz służy do zapisania profilu pacjenta w systemie PostOpCare.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    with st.form("add_patient_form"):
        col1, col2 = st.columns(2)

        with col1:
            first_name = st.text_input("Imię pacjenta")
            last_name = st.text_input("Nazwisko pacjenta")
            age = st.number_input("Wiek", min_value=1, max_value=120, step=1)
            gender = st.selectbox("Płeć", ["Kobieta", "Mężczyzna", "Inna / nie podano"])

        with col2:
            surgery_type = st.text_input(
                "Typ zabiegu",
                placeholder="np. appendektomia, artroskopia kolana"
            )
            surgery_date = st.date_input("Data zabiegu")
            doctor_name = st.text_input(
                "Lekarz prowadzący",
                placeholder="np. dr Anna Nowak"
            )

        submitted = st.form_submit_button("Zapisz pacjenta")

        if submitted:
            try:
                add_patient(
                    user_id=None,
                    first_name=first_name,
                    last_name=last_name,
                    age=age,
                    gender=gender,
                    surgery_type=surgery_type,
                    surgery_date=surgery_date,
                    doctor_name=doctor_name
                )

                st.success("Pacjent został dodany poprawnie.")

            except ValueError as error:
                st.error(str(error))


def show_patients_list():
    render_hero(
        "Lista pacjentów",
        "Przegląd pacjentów zapisanych w systemie PostOpCare."
    )

    patients = list_patients()

    if not patients:
        st.info("Brak dodanych pacjentów.")
        return

    col1, col2, col3 = st.columns(3)

    with col1:
        render_icon_stat("👥", "Liczba pacjentów", len(patients))

    with col2:
        render_icon_stat("🩺", "Aktywne profile", len(patients))

    with col3:
        render_icon_stat("📋", "Widok", "Karty + tabela")

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Karty pacjentów</div>
            <div class="section-subtitle">
                Poniżej znajduje się szybki podgląd najważniejszych informacji o pacjentach.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    for i in range(0, len(patients), 2):
        cols = st.columns(2)

        with cols[0]:
            render_patient_card(patients[i])

        if i + 1 < len(patients):
            with cols[1]:
                render_patient_card(patients[i + 1])

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Tabela pacjentów</div>
            <div class="section-subtitle">
                Widok tabelaryczny ułatwia szybkie przeglądanie i kopiowanie danych.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    data = []

    for patient in patients:
        data.append({
            "ID": patient["id"],
            "Imię": patient["first_name"],
            "Nazwisko": patient["last_name"],
            "Wiek": patient["age"],
            "Płeć": patient["gender"],
            "Typ zabiegu": patient["surgery_type"],
            "Data zabiegu": patient["surgery_date"],
            "Lekarz prowadzący": patient["doctor_name"],
            "Dodano": patient["created_at"]
        })

    df = pd.DataFrame(data)
    st.dataframe(df, use_container_width=True)


def render_patient_card(patient):
    """
    Wyświetla pojedynczą kartę pacjenta w widoku listy pacjentów.
    """

    st.markdown(
        f"""
        <div class="patient-card">
            <div class="patient-card-title">
                👤 {patient["first_name"]} {patient["last_name"]}
            </div>
            <div class="patient-card-meta">
                <b>Wiek:</b> {patient["age"]} lat<br>
                <b>Płeć:</b> {patient["gender"]}<br>
                <b>Typ zabiegu:</b> {patient["surgery_type"]}<br>
                <b>Data zabiegu:</b> {patient["surgery_date"]}<br>
                <b>Lekarz prowadzący:</b> {patient["doctor_name"]}<br>
                <b>ID pacjenta:</b> {patient["id"]}
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_doctor_checkups_history():
    render_hero(
        "Historia wpisów",
        "Przegląd dziennych formularzy kontrolnych z możliwością filtrowania po pacjencie i zakresie dat."
    )

    all_checkups = list_all_checkups()

    if not all_checkups:
        st.info("Brak zapisanych dziennych wpisów kontrolnych.")
        return

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Filtry historii</div>
            <div class="section-subtitle">
                Wybierz pacjenta oraz zakres dat, aby zawęzić listę wpisów kontrolnych.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    patient_options = get_patient_options()

    filter_col1, filter_col2, filter_col3 = st.columns(3)

    with filter_col1:
        selected_patient_filter = st.selectbox(
            "Pacjent",
            ["Wszyscy pacjenci"] + list(patient_options.keys())
        )

    with filter_col2:
        start_date = st.date_input("Data od", value=None)

    with filter_col3:
        end_date = st.date_input("Data do", value=None)

    filtered_checkups = all_checkups

    if selected_patient_filter != "Wszyscy pacjenci":
        selected_patient_id = patient_options[selected_patient_filter]
        filtered_checkups = [
            checkup for checkup in filtered_checkups
            if checkup["patient_id"] == selected_patient_id
        ]

    filtered_checkups = filter_checkups_by_date(
        checkups=filtered_checkups,
        start_date=start_date,
        end_date=end_date
    )

    if not filtered_checkups:
        st.warning("Brak wpisów spełniających wybrane kryteria.")
        return

    df = build_checkups_dataframe(filtered_checkups)

    if selected_patient_filter != "Wszyscy pacjenci":
        show_patient_summary_card(filtered_checkups)
        show_patient_trend_card(filtered_checkups)
        show_checkup_chart_stats(filtered_checkups)
        show_checkup_charts(filtered_checkups)
    else:
        st.markdown(
            f"""
        <div class="custom-card">
            <div class="section-title">Podsumowanie zbiorcze</div>
            <div class="section-subtitle">
                Aktualnie wyświetlasz wpisy wielu pacjentów. 
                Aby zobaczyć automatyczne podsumowanie i wykresy konkretnego pacjenta, wybierz jednego pacjenta w filtrze.
            </div>
        </div>
        """,
            unsafe_allow_html=True
     )

    st.dataframe(df, use_container_width=True)

    st.markdown(
        f"""
        <div class="custom-card">
            <div class="section-title">Podsumowanie filtrowania</div>
            <div class="section-subtitle">
                Liczba znalezionych wpisów: <b>{len(filtered_checkups)}</b>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_patient_checkups_history():
    render_hero(
        "Moja historia",
        "Przegląd Twoich dziennych wpisów kontrolnych po zabiegu."
    )

    patient_options = get_patient_options()

    if not patient_options:
        st.warning("Brak pacjentów w systemie. Najpierw lekarz musi dodać pacjenta.")
        return

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Wybór pacjenta</div>
            <div class="section-subtitle">
                W tej wersji demonstracyjnej wybierz profil pacjenta, którego historię chcesz zobaczyć.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    selected_patient = st.selectbox(
        "Wybierz pacjenta",
        list(patient_options.keys())
    )

    patient_id = patient_options[selected_patient]

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        start_date = st.date_input("Data od", value=None, key="patient_history_start")

    with filter_col2:
        end_date = st.date_input("Data do", value=None, key="patient_history_end")

    checkups = list_patient_checkups(patient_id)

    filtered_checkups = filter_checkups_by_date(
        checkups=checkups,
        start_date=start_date,
        end_date=end_date
    )

    if not filtered_checkups:
        st.info("Brak wpisów kontrolnych dla wybranego pacjenta i zakresu dat.")
        return

    df = build_checkups_dataframe(filtered_checkups)

    if "Pacjent" in df.columns:
        df = df.drop(columns=["Pacjent"])

    show_patient_summary_card(filtered_checkups)
    show_patient_trend_card(filtered_checkups)

    show_checkup_chart_stats(filtered_checkups)
    show_checkup_charts(filtered_checkups)

    st.dataframe(df, use_container_width=True)

    latest_checkup = filtered_checkups[0]

    badge_html = get_risk_badge_html(latest_checkup["risk_level"])

    st.markdown(
        f"""
        <div class="custom-card">
            <div class="section-title">Ostatni status pacjenta</div>
            <div class="section-subtitle">
                Najnowszy wpis z dnia {latest_checkup["checkup_date"]}.
            </div>
            {badge_html}
            <p style="margin-top: 16px; color: #2b1726;">
                {latest_checkup["recommendation"]}
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


def show_alerts_panel():
    render_hero(
        "Panel alertów",
        "Lista alertów medycznych wygenerowanych na podstawie dziennych wpisów kontrolnych pacjentów."
    )

    alerts = list_alerts()

    if not alerts:
        st.info("Brak alertów w systemie.")
        return

    unchecked_count = sum(1 for alert in alerts if alert["is_checked"] == 0)
    high_risk_count = sum(1 for alert in alerts if alert["risk_level"] == "Wysokie")
    checked_count = sum(1 for alert in alerts if alert["is_checked"] == 1)

    col1, col2, col3 = st.columns(3)

    with col1:
        render_icon_stat("⏳", "Alerty do sprawdzenia", unchecked_count)

    with col2:
        render_icon_stat("🔴", "Alerty wysokiego ryzyka", high_risk_count)

    with col3:
        render_icon_stat("✅", "Alerty sprawdzone", checked_count)

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Filtry alertów</div>
            <div class="section-subtitle">
                Możesz filtrować alerty według statusu oraz poziomu ryzyka.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        status_filter = st.selectbox(
            "Status alertu",
            ["Wszystkie", "Do sprawdzenia", "Sprawdzone"]
        )

    with filter_col2:
        risk_filter = st.selectbox(
            "Poziom ryzyka",
            ["Wszystkie", "Średnie", "Wysokie"]
        )

    filtered_alerts = alerts

    if status_filter == "Do sprawdzenia":
        filtered_alerts = [
            alert for alert in filtered_alerts
            if alert["is_checked"] == 0
        ]

    elif status_filter == "Sprawdzone":
        filtered_alerts = [
            alert for alert in filtered_alerts
            if alert["is_checked"] == 1
        ]

    if risk_filter != "Wszystkie":
        filtered_alerts = [
            alert for alert in filtered_alerts
            if alert["risk_level"] == risk_filter
        ]

    if not filtered_alerts:
        st.warning("Brak alertów spełniających wybrane kryteria.")
        return

    for alert in filtered_alerts:
        patient_name = f"{alert['first_name']} {alert['last_name']}"
        badge_html = get_risk_badge_html(alert["risk_level"])
        status_label = get_alert_status_label(alert["is_checked"])

        if alert["risk_level"] == "Wysokie":
            card_class = "alert-card alert-card-high"
        else:
            card_class = "alert-card alert-card-medium"

        st.markdown(
            f"""
            <div class="{card_class}">
                <div class="section-title">{patient_name}</div>
                <div class="section-subtitle">
                    Alert ID: {alert["id"]} | Wpis ID: {alert["checkup_id"]} | Data utworzenia: {alert["created_at"]}
                </div>
                {badge_html}
                <p style="margin-top: 16px; color: #2b1726; line-height: 1.55;">
                    {alert["message"]}
                </p>
                <p style="font-weight: 800; color: #541f3f;">
                    Status: {status_label}
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        if alert["is_checked"] == 0:
            doctor_note = st.text_area(
                "Notatka lekarza",
                placeholder="np. Skontaktowano się z pacjentem. Zalecono kontrolę rany.",
                key=f"doctor_note_{alert['id']}"
            )

            if st.button(
                "Oznacz jako sprawdzony",
                key=f"check_alert_{alert['id']}"
            ):
                try:
                    check_alert(alert["id"], doctor_note)
                    st.success("Alert został oznaczony jako sprawdzony.")
                    st.rerun()
                except ValueError as error:
                    st.error(str(error))

        else:
            note = alert["doctor_note"] if alert["doctor_note"] else "Brak notatki."
            checked_at = alert["checked_at"] if alert["checked_at"] else "Brak daty."

            st.markdown(
                f"""
                <div class="custom-card">
                    <div class="section-title">📝 Notatka lekarza</div>
                    <div class="section-subtitle">
                        Alert sprawdzono: {checked_at}
                    </div>
                    <p style="margin-top: 10px; color: #2b1726; line-height: 1.55;">
                        {note}
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )


def show_doctor_patient_summary():
    render_hero(
        "Podsumowanie pacjenta",
        "Automatyczna analiza stanu pacjenta na podstawie dziennych wpisów kontrolnych."
    )

    patient_options = get_patient_options()

    if not patient_options:
        st.warning("Brak pacjentów w systemie.")
        return

    selected_patient = st.selectbox(
        "Wybierz pacjenta",
        list(patient_options.keys())
    )

    patient_id = patient_options[selected_patient]

    checkups = list_patient_checkups(patient_id)

    if not checkups:
        st.info("Wybrany pacjent nie ma jeszcze żadnych wpisów kontrolnych.")
        return

    filter_col1, filter_col2 = st.columns(2)

    with filter_col1:
        start_date = st.date_input("Data od", value=None, key="summary_start_date")

    with filter_col2:
        end_date = st.date_input("Data do", value=None, key="summary_end_date")

    filtered_checkups = filter_checkups_by_date(
        checkups=checkups,
        start_date=start_date,
        end_date=end_date
    )

    if not filtered_checkups:
        st.warning("Brak wpisów dla wybranego zakresu dat.")
        return

    show_patient_summary_card(filtered_checkups)
    show_patient_trend_card(filtered_checkups)
    show_checkup_chart_stats(filtered_checkups)
    show_checkup_charts(filtered_checkups)
    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Ostatnie wpisy użyte do analizy</div>
            <div class="section-subtitle">
                Poniżej znajduje się tabela wpisów, na podstawie których system wygenerował podsumowanie.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    df = build_checkups_dataframe(filtered_checkups)

    if "Pacjent" in df.columns:
        df = df.drop(columns=["Pacjent"])

    st.dataframe(df, use_container_width=True)


def show_pdf_report_panel():
    render_hero(
        "Raport PDF",
        "Wygeneruj raport medyczny pacjenta z automatycznym podsumowaniem, historią wpisów i rekomendacją."
    )

    patient_options = get_patient_options()

    if not patient_options:
        st.warning("Brak pacjentów w systemie.")
        return

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Konfiguracja raportu</div>
            <div class="section-subtitle">
                Wybierz pacjenta i zakres dat, które mają zostać uwzględnione w raporcie PDF.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    selected_patient = st.selectbox(
        "Wybierz pacjenta",
        list(patient_options.keys()),
        key="pdf_report_patient"
    )

    patient_id = patient_options[selected_patient]
    patient = get_patient(patient_id)

    col1, col2 = st.columns(2)

    with col1:
        start_date = st.date_input("Data od", value=None, key="pdf_start_date")

    with col2:
        end_date = st.date_input("Data do", value=None, key="pdf_end_date")

    checkups = list_patient_checkups(patient_id)

    filtered_checkups = filter_checkups_by_date(
        checkups=checkups,
        start_date=start_date,
        end_date=end_date
    )

    if filtered_checkups:
        show_patient_summary_card(filtered_checkups)

        st.markdown(
            f"""
            <div class="custom-card">
                <div class="section-title">Zakres raportu</div>
                <div class="section-subtitle">
                    Raport obejmie <b>{len(filtered_checkups)}</b> wpisów kontrolnych.
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.info("Brak wpisów kontrolnych dla wybranego pacjenta i zakresu dat.")

    if st.button("Generuj raport PDF"):
        try:
            report_path = generate_patient_pdf_report(
                patient=patient,
                checkups=filtered_checkups
            )

            st.success("Raport PDF został wygenerowany poprawnie.")

            with open(report_path, "rb") as pdf_file:
                st.download_button(
                    label="Pobierz raport PDF",
                    data=pdf_file,
                    file_name=report_path.name,
                    mime="application/pdf"
                )

            st.info(f"Plik zapisano lokalnie w: {report_path}")

        except Exception as error:
            st.error(f"Nie udało się wygenerować raportu PDF: {error}")


def show_doctor_dashboard():
    render_hero(
        "Panel lekarza",
        "Zarządzaj pacjentami, monitoruj alerty i szybko identyfikuj przypadki wymagające uwagi."
    )

    patients = list_patients()
    high_risk_alerts = get_high_risk_alerts_count()
    unchecked_alerts = get_unchecked_alerts_count()
    all_checkups = list_all_checkups()

    today_checkups_count = len(all_checkups)

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        render_icon_stat("👥", "Liczba pacjentów", len(patients))

    with col2:
        render_icon_stat("📋", "Liczba wpisów", today_checkups_count)

    with col3:
        render_icon_stat("🔴", "Wysokie alerty", high_risk_alerts)

    with col4:
        render_icon_stat("⏳", "Alerty do sprawdzenia", unchecked_alerts)

    st.markdown(
        """
        <div class="custom-card">
            <div class="section-title">Centrum monitorowania</div>
            <div class="section-subtitle">
                Dashboard prezentuje najważniejsze informacje o pacjentach, aktualnym poziomie ryzyka oraz alertach wymagających reakcji lekarza.
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    show_risk_distribution_section()
    show_priority_patients_section()
    show_latest_alerts_section()


def show_doctor_panel():
    user = st.session_state["user"]

    with st.sidebar:
        render_sidebar_header(user)

        page = st.radio(
            "Menu lekarza",
            [
                "Panel główny",
                "Dodaj pacjenta",
                "Lista pacjentów",
                "Profil pacjenta",
                "Dodaj dzienny wpis",
                "Historia wpisów",
                "Panel alertów",
                "Podsumowanie pacjenta",
                "Raport PDF"
            ]
        )

        if st.button("Wyloguj"):
            st.session_state.pop("user", None)
            st.rerun()

    if page == "Panel główny":
        show_doctor_dashboard()

    elif page == "Dodaj pacjenta":
        show_add_patient_form()

    elif page == "Lista pacjentów":
        show_patients_list()

    elif page == "Profil pacjenta":
        show_patient_profile()

    elif page == "Dodaj dzienny wpis":
        show_add_checkup_form()

    elif page == "Historia wpisów":
        show_doctor_checkups_history()

    elif page == "Panel alertów":
        show_alerts_panel()

    elif page == "Podsumowanie pacjenta":
        show_doctor_patient_summary()

    elif page == "Raport PDF":
        show_pdf_report_panel()


def main():
    load_css()

    if "user" not in st.session_state:
        show_login_page()
        return

    user = st.session_state["user"]

    if user["role"] == "patient":
        show_patient_panel()
    elif user["role"] == "doctor":
        show_doctor_panel()
    else:
        st.error("Nieznana rola użytkownika.")


main()