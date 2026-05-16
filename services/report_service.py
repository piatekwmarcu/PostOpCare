from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle
)

from services.summary_service import generate_patient_summary, analyze_patient_trend


REPORTS_DIR = Path("reports/generated")
REPORTS_DIR.mkdir(parents=True, exist_ok=True)


def register_fonts():
    """
    Rejestruje font obsługujący polskie znaki.
    Na macOS używamy Arial z folderu systemowego.
    """

    regular_font_path = Path("/System/Library/Fonts/Supplemental/Arial.ttf")
    bold_font_path = Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf")

    if regular_font_path.exists():
        pdfmetrics.registerFont(TTFont("PostOpFont", str(regular_font_path)))
    else:
        pdfmetrics.registerFont(TTFont("PostOpFont", "Helvetica"))

    if bold_font_path.exists():
        pdfmetrics.registerFont(TTFont("PostOpFont-Bold", str(bold_font_path)))
    else:
        pdfmetrics.registerFont(TTFont("PostOpFont-Bold", "Helvetica-Bold"))


register_fonts()


def _safe_text(value):
    """
    Zamienia None na pusty tekst.
    """
    if value is None:
        return ""
    return str(value)


def _risk_color(risk_level):
    """
    Zwraca kolor tła dla poziomu ryzyka.
    """

    if risk_level == "Niskie":
        return colors.HexColor("#d9ead3")

    if risk_level == "Średnie":
        return colors.HexColor("#fce5cd")

    if risk_level == "Wysokie":
        return colors.HexColor("#f4cccc")

    return colors.HexColor("#ede5cf")


def generate_patient_pdf_report(patient, checkups):
    """
    Generuje raport PDF dla wybranego pacjenta na podstawie wpisów kontrolnych.
    Zwraca ścieżkę do wygenerowanego pliku.
    """

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    patient_name = f"{patient['first_name']}_{patient['last_name']}".replace(" ", "_")
    file_name = f"raport_{patient_name}_{timestamp}.pdf"
    file_path = REPORTS_DIR / file_name

    doc = SimpleDocTemplate(
        str(file_path),
        pagesize=A4,
        rightMargin=1.6 * cm,
        leftMargin=1.6 * cm,
        topMargin=1.5 * cm,
        bottomMargin=1.5 * cm
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "PostOpCareTitle",
        parent=styles["Title"],
        fontName="PostOpFont-Bold",
        fontSize=22,
        leading=28,
        textColor=colors.HexColor("#541f3f"),
        alignment=TA_CENTER,
        spaceAfter=16
    )

    subtitle_style = ParagraphStyle(
        "PostOpCareSubtitle",
        parent=styles["Normal"],
        fontName="PostOpFont",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#7a6670"),
        alignment=TA_CENTER,
        spaceAfter=18
    )

    heading_style = ParagraphStyle(
        "PostOpCareHeading",
        parent=styles["Heading2"],
        fontName="PostOpFont-Bold",
        fontSize=14,
        leading=18,
        textColor=colors.HexColor("#541f3f"),
        spaceBefore=12,
        spaceAfter=8
    )

    normal_style = ParagraphStyle(
        "PostOpCareNormal",
        parent=styles["Normal"],
        fontName="PostOpFont",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#2b1726"),
        alignment=TA_LEFT
    )

    strong_style = ParagraphStyle(
        "PostOpCareStrong",
        parent=styles["Normal"],
        fontName="PostOpFont-Bold",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#541f3f"),
        alignment=TA_LEFT
    )

    elements = []

    elements.append(Paragraph("PostOpCare", title_style))
    elements.append(Paragraph("Raport monitorowania pacjenta po zabiegu chirurgicznym", subtitle_style))

    elements.append(Paragraph("Dane pacjenta", heading_style))

    patient_data = [
        ["Imię i nazwisko", f"{patient['first_name']} {patient['last_name']}"],
        ["Wiek", _safe_text(patient["age"])],
        ["Płeć", _safe_text(patient["gender"])],
        ["Typ zabiegu", _safe_text(patient["surgery_type"])],
        ["Data zabiegu", _safe_text(patient["surgery_date"])],
        ["Lekarz prowadzący", _safe_text(patient["doctor_name"])],
        ["Data wygenerowania raportu", datetime.now().strftime("%Y-%m-%d %H:%M")]
    ]

    patient_table = Table(patient_data, colWidths=[5 * cm, 11 * cm])
    patient_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#ede5cf")),
        ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#2b1726")),
        ("FONTNAME", (0, 0), (0, -1), "PostOpFont-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "PostOpFont"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d39c83")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(patient_table)
    elements.append(Spacer(1, 10))

    summary = generate_patient_summary(checkups)

    elements.append(Paragraph("Automatyczne podsumowanie", heading_style))

    summary_table = Table([
        ["Status ogólny", _safe_text(summary["status"])],
        ["Poziom ryzyka", _safe_text(summary["risk_level"])],
        ["Liczba wpisów", _safe_text(summary.get("total_checkups", 0))],
        ["Średnia temperatura", f'{summary.get("average_temperature", "-")} °C'],
        ["Najwyższa temperatura", f'{summary.get("max_temperature", "-")} °C'],
        ["Średni poziom bólu", f'{summary.get("average_pain", "-")}/10'],
        ["Najwyższy poziom bólu", f'{summary.get("max_pain", "-")}/10'],
        ["Wpisy wysokiego ryzyka", _safe_text(summary.get("high_risk_count", 0))],
        ["Wpisy średniego ryzyka", _safe_text(summary.get("medium_risk_count", 0))],
        ["Wpisy niskiego ryzyka", _safe_text(summary.get("low_risk_count", 0))]
    ], colWidths=[5 * cm, 11 * cm])

    summary_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#ede5cf")),
        ("BACKGROUND", (1, 1), (1, 1), _risk_color(summary["risk_level"])),
        ("FONTNAME", (0, 0), (0, -1), "PostOpFont-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "PostOpFont"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d39c83")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(summary_table)
    elements.append(Spacer(1, 10))

    elements.append(Paragraph("Opis podsumowania", heading_style))
    elements.append(Paragraph(_safe_text(summary["summary"]), normal_style))
    elements.append(Spacer(1, 8))

    elements.append(Paragraph("Rekomendacja", heading_style))
    elements.append(Paragraph(_safe_text(summary["recommendation"]), strong_style)) 
    elements.append(Spacer(1, 12))

    trend = analyze_patient_trend(checkups)

    elements.append(Paragraph("Trend stanu pacjenta", heading_style))

    trend_table = Table([
        ["Trend", _safe_text(trend["trend"])],
        ["Opis", _safe_text(trend["description"])]
    ], colWidths=[5 * cm, 11 * cm])

    trend_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#ede5cf")),
        ("FONTNAME", (0, 0), (0, -1), "PostOpFont-Bold"),
        ("FONTNAME", (1, 0), (1, -1), "PostOpFont"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#d39c83")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 7),
        ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))

    elements.append(trend_table)
    elements.append(Spacer(1, 12))

    elements.append(Paragraph("Historia wpisów kontrolnych", heading_style))

    if not checkups:
        elements.append(Paragraph("Brak wpisów kontrolnych dla wybranego pacjenta.", normal_style))
    else:
        table_data = [
            [
                "Data",
                "Temp.",
                "Ból",
                "Ryzyko",
                "Obrzęk",
                "Zaczerw.",
                "Wydziel.",
                "Samopoczucie"
            ]
        ]

        for checkup in checkups:
            table_data.append([
                _safe_text(checkup["checkup_date"]),
                f'{checkup["temperature"]} °C',
                f'{checkup["pain_level"]}/10',
                _safe_text(checkup["risk_level"]),
                "Tak" if checkup["swelling"] else "Nie",
                "Tak" if checkup["redness"] else "Nie",
                "Tak" if checkup["discharge"] else "Nie",
                _safe_text(checkup["mood"])
            ])

        checkups_table = Table(
            table_data,
            colWidths=[
                2.3 * cm,
                1.8 * cm,
                1.5 * cm,
                2.0 * cm,
                1.8 * cm,
                2.1 * cm,
                2.0 * cm,
                2.5 * cm
            ]
        )

        table_style = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#541f3f")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#fffaf2")),
            ("FONTNAME", (0, 0), (-1, 0), "PostOpFont-Bold"),
            ("FONTNAME", (0, 1), (-1, -1), "PostOpFont"),
            ("FONTSIZE", (0, 0), (-1, -1), 7.5),
            ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#d39c83")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4),
            ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]

        for row_index, checkup in enumerate(checkups, start=1):
            if checkup["risk_level"] == "Niskie":
                table_style.append(("BACKGROUND", (3, row_index), (3, row_index), colors.HexColor("#d9ead3")))
            elif checkup["risk_level"] == "Średnie":
                table_style.append(("BACKGROUND", (3, row_index), (3, row_index), colors.HexColor("#fce5cd")))
            elif checkup["risk_level"] == "Wysokie":
                table_style.append(("BACKGROUND", (3, row_index), (3, row_index), colors.HexColor("#f4cccc")))

        checkups_table.setStyle(TableStyle(table_style))
        elements.append(checkups_table)

    elements.append(Spacer(1, 14))

    disclaimer = (
        "Uwaga: raport ma charakter informacyjny i wspiera monitorowanie stanu pacjenta. "
        "Nie stanowi diagnozy medycznej ani nie zastępuje konsultacji z lekarzem."
    )

    elements.append(Paragraph(disclaimer, normal_style))

    doc.build(elements)

    return file_path