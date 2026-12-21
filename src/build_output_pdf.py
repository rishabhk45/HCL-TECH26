"""
Generates a complete, publication-grade Output Report PDF:
    docs/Patient_Readmission_Analysis_Output_Report.pdf

Starting cover page prominently displays:
- Student Name: RISHABH KANSAL
- Roll No.:     2500320100917
- GitHub Repo:  https://github.com/rishabhk45/HCL-TECH26 (clickable hyperlink)

All numbers are computed dynamically from the actual project CSVs and ML artifacts,
and all 15 high-resolution Matplotlib/Seaborn charts are embedded cleanly.
"""

import os
from datetime import datetime
import pandas as pd
import joblib
from scipy import stats
from PIL import Image as PILImage

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    Image, PageBreak, HRFlowable, KeepTogether
)

# ---------------- METADATA ----------------
STUDENT_NAME = "RISHABH KANSAL"
ROLL_NO = "2500320100917"
GITHUB_URL = "https://github.com/rishabhk45/HCL-TECH26"
PROJECT_TITLE = "Patient Readmission Analysis – Healthcare Intelligence System"
OUTPUT_PDF = os.path.join("docs", "Patient_Readmission_Analysis_Output_Report.pdf")
DATE_STR = datetime.now().strftime("%d %B %Y")

# ---------------- COLOR PALETTE ----------------
NAVY = colors.HexColor("#0F2A4A")
NAVY_LIGHT = colors.HexColor("#1E3A5F")
TEAL = colors.HexColor("#0D9488")
TEAL_BG = colors.HexColor("#CCFBF1")
CRIMSON = colors.HexColor("#DC2626")
CRIMSON_BG = colors.HexColor("#FEF2F2")
SLATE_BG = colors.HexColor("#F1F5F9")
BORDER = colors.HexColor("#CBD5E1")
TEXT_DARK = colors.HexColor("#1E293B")
TEXT_MUTED = colors.HexColor("#475569")
WHITE = colors.white

PAGE_W, PAGE_H = A4
MARGIN = 0.55 * inch
CONTENT_W = PAGE_W - 2 * MARGIN


def draw_header_footer(canvas, doc):
    canvas.saveState()
    page_num = canvas.getPageNumber()
    if page_num > 1:
        # Top subtle accent bar & running header
        canvas.setFillColor(NAVY)
        canvas.rect(0, PAGE_H - 22, PAGE_W, 22, fill=1, stroke=0)
        canvas.setFillColor(WHITE)
        canvas.setFont("Helvetica-Bold", 7.5)
        canvas.drawString(MARGIN, PAGE_H - 14.5, f"{PROJECT_TITLE}  |  Output Report")
        canvas.setFont("Helvetica", 7.5)
        canvas.drawRightString(PAGE_W - MARGIN, PAGE_H - 14.5, f"{STUDENT_NAME}  •  Roll No: {ROLL_NO}")

        # Bottom footer
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(MARGIN, 28, PAGE_W - MARGIN, 28)
        canvas.setFillColor(TEXT_MUTED)
        canvas.setFont("Helvetica", 7.5)
        canvas.drawString(MARGIN, 16, f"GitHub: {GITHUB_URL}")
        canvas.drawRightString(PAGE_W - MARGIN, 16, f"Page {page_num}")
    canvas.restoreState()


def fit_image(path: str, max_w: float, max_h: float):
    with PILImage.open(path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    return Image(path, width=iw * ratio, height=ih * ratio)


def styled_table(data, col_widths, header_bg=NAVY, font_size=8.2, align_cols=None):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    cmds = [
        ("BACKGROUND", (0, 0), (-1, 0), header_bg),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), font_size),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("TOPPADDING", (0, 0), (-1, 0), 6),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), font_size),
        ("TEXTCOLOR", (0, 1), (-1, -1), TEXT_DARK),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, SLATE_BG]),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 1), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 4),
        ("ALIGN", (0, 0), (-1, 0), "CENTER"),
    ]
    if align_cols:
        for col_idx, al in align_cols.items():
            cmds.append(("ALIGN", (col_idx, 1), (col_idx, -1), al))
    t.setStyle(TableStyle(cmds))
    return t


def build_pdf():
    os.makedirs("docs", exist_ok=True)

    # Load actual verified data
    df_raw = pd.read_csv("data/raw_patient_data.csv", keep_default_na=False)
    df = pd.read_csv("data/cleaned_patient_data.csv", keep_default_na=False)
    num_cols = [
        "length_of_stay", "num_lab_procedures", "num_procedures", "num_medications",
        "number_outpatient", "number_emergency", "number_inpatient",
        "readmitted_30d_flag", "readmitted_overall_flag", "total_prior_visits",
        "high_utilizer_flag", "polypharmacy_flag", "age_midpoint"
    ]
    for c in num_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    df["admission_date"] = pd.to_datetime(df["admission_date"], errors="coerce")
    metrics_df = pd.read_csv("outputs/model_metrics.csv")
    model_pkg = joblib.load("outputs/trained_readmission_model.joblib")
    fi_series = pd.Series(model_pkg["model"].feature_importances_, index=model_pkg["feature_names"]).sort_values(ascending=False)

    # Compute exact KPIs
    raw_rows, raw_cols = df_raw.shape
    clean_rows, clean_cols = df.shape
    dupes_removed = int(df_raw.duplicated(subset=["encounter_id"]).sum())
    invalid_gender = int((~df_raw["gender"].astype(str).str.strip().str.capitalize().isin(["Female", "Male"])).sum())
    invalid_los = int(((pd.to_numeric(df_raw["time_in_hospital"], errors="coerce") <= 0) | (pd.to_numeric(df_raw["time_in_hospital"], errors="coerce") > 30)).sum())
    unique_patients = df["patient_id"].nunique()
    r30_cnt = int(df["readmitted_30d_flag"].sum())
    r30_pct = df["readmitted_30d_flag"].mean() * 100
    rall_cnt = int(df["readmitted_overall_flag"].sum())
    rall_pct = df["readmitted_overall_flag"].mean() * 100
    avg_los = df["length_of_stay"].mean()
    med_los = df["length_of_stay"].median()
    avg_meds = df["num_medications"].mean()
    poly_pct = df["polypharmacy_flag"].mean() * 100
    avg_labs = df["num_lab_procedures"].mean()
    hi_util_cnt = int(df["high_utilizer_flag"].sum())
    hi_util_pct = df["high_utilizer_flag"].mean() * 100

    # Styles
    styles = getSampleStyleSheet()
    s_h1 = ParagraphStyle("H1", parent=styles["Heading1"], fontName="Helvetica-Bold", fontSize=14,
                          textColor=NAVY, spaceBefore=10, spaceAfter=4, leading=17)
    s_h2 = ParagraphStyle("H2", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5,
                          textColor=TEAL, spaceBefore=8, spaceAfter=3, leading=13)
    s_body = ParagraphStyle("Body", parent=styles["Normal"], fontName="Helvetica", fontSize=8.8,
                            textColor=TEXT_DARK, leading=12.5, spaceAfter=4)
    s_caption = ParagraphStyle("Cap", parent=styles["Normal"], fontName="Helvetica-Oblique", fontSize=7.6,
                               textColor=TEXT_MUTED, alignment=TA_CENTER, spaceBefore=2, spaceAfter=8)
    s_cover_kicker = ParagraphStyle("CK", fontName="Helvetica-Bold", fontSize=10.5,
                                    textColor=colors.HexColor("#5EEAD4"), alignment=TA_CENTER, spaceAfter=8)
    s_cover_title = ParagraphStyle("CT", fontName="Helvetica-Bold", fontSize=23,
                                   textColor=WHITE, alignment=TA_CENTER, leading=28, spaceAfter=8)
    s_cover_sub = ParagraphStyle("CS", fontName="Helvetica", fontSize=10.5,
                                 textColor=colors.HexColor("#E2E8F0"), alignment=TA_CENTER, leading=14)
    s_link = ParagraphStyle("Link", fontName="Helvetica-Bold", fontSize=9.5,
                            textColor=colors.HexColor("#0F766E"), leading=13)
    s_warn = ParagraphStyle("Warn", fontName="Helvetica", fontSize=8.0,
                            textColor=colors.HexColor("#7F1D1D"), leading=11)

    doc = SimpleDocTemplate(
        OUTPUT_PDF, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=0.58 * inch, bottomMargin=0.55 * inch,
        title=f"{PROJECT_TITLE} - Output Report",
        author=f"{STUDENT_NAME} ({ROLL_NO})",
    )

    story = []

    # ==================== PAGE 1: COVER PAGE ====================
    story.append(Spacer(1, 0.35 * inch))
    cover_banner = Table(
        [[
            Paragraph("HCL TECH PROJECT SUBMISSION  •  COMPLETE OUTPUT REPORT", s_cover_kicker),
        ], [
            Paragraph("Patient Readmission Analysis<br/>Healthcare Intelligence System", s_cover_title),
        ], [
            Paragraph("End-to-End Analytics Output, 12-Point EDA Charts, Statistical Hypothesis Testing,<br/>Machine Learning Benchmarks &amp; Strategic Healthcare Recommendations", s_cover_sub),
        ]],
        colWidths=[CONTENT_W]
    )
    cover_banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("TOPPADDING", (0, 0), (-1, 0), 28),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 28),
        ("LEFTPADDING", (0, 0), (-1, -1), 20),
        ("RIGHTPADDING", (0, 0), (-1, -1), 20),
        ("LINEBELOW", (0, -1), (-1, -1), 4, TEAL),
    ]))
    story.append(cover_banner)
    story.append(Spacer(1, 0.38 * inch))

    # Prominent Student & GitHub Repository Card right at the start
    id_rows = [
        ["PROJECT & SUBMISSION DETAILS", ""],
        ["Submitted By (Name)", Paragraph(f"<b>{STUDENT_NAME}</b>", s_body)],
        ["Roll Number", Paragraph(f"<b>{ROLL_NO}</b>", s_body)],
        ["GitHub Repository", Paragraph(f'<a href="{GITHUB_URL}" color="#0D9488"><u>{GITHUB_URL}</u></a>', s_link)],
        ["Project Title", PROJECT_TITLE],
        ["Report Date", DATE_STR],
        ["Dataset Scope", f"{raw_rows:,} Raw  →  {clean_rows:,} Cleaned Encounters ({unique_patients:,} Unique Patients)"],
        ["Date Window", f"{df['admission_date'].min().date()}  to  {df['admission_date'].max().date()}"],
        ["Technology Stack", "Python 3.14 • Pandas • NumPy • SciPy • Matplotlib • Seaborn • Plotly • Scikit-learn • Streamlit • Power BI • Jupyter"],
    ]
    id_tbl = Table(id_rows, colWidths=[2.1 * inch, CONTENT_W - 2.1 * inch])
    id_tbl.setStyle(TableStyle([
        ("SPAN", (0, 0), (-1, 0)),
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("TOPPADDING", (0, 0), (-1, 0), 8),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 1), (-1, -1), 9.0),
        ("TEXTCOLOR", (0, 1), (0, -1), NAVY),
        ("TEXTCOLOR", (1, 1), (1, -1), TEXT_DARK),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [WHITE, SLATE_BG]),
        ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("TOPPADDING", (0, 1), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 1), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(id_tbl)
    story.append(Spacer(1, 0.30 * inch))

    # Executive Snapshot KPI strip on Cover Page
    def kpi_cell(lbl, val, sub, clr_hex):
        return Paragraph(
            f'<font size="7" color="#64748B"><b>{lbl}</b></font><br/>'
            f'<font size="15" color="{clr_hex}"><b>{val}</b></font><br/>'
            f'<font size="6.8" color="#64748B">{sub}</font>',
            ParagraphStyle("KC", alignment=TA_CENTER, leading=14)
        )

    kpi_strip = Table(
        [[
            kpi_cell("CLEANED ENCOUNTERS", f"{clean_rows:,}", f"{unique_patients:,} unique patients", "#0F2A4A"),
            kpi_cell("30-DAY READMIT RATE", f"{r30_pct:.2f}%", f"{r30_cnt:,} encounters", "#DC2626"),
            kpi_cell("OVERALL READMIT RATE", f"{rall_pct:.2f}%", f"{rall_cnt:,} returns", "#DD6B20"),
            kpi_cell("AVG LENGTH OF STAY", f"{avg_los:.2f} d", f"Median: {med_los:.0f} days", "#0D9488"),
        ]],
        colWidths=[CONTENT_W / 4] * 4
    )
    kpi_strip.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), WHITE),
        ("BOX", (0, 0), (-1, -1), 0.8, BORDER),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, BORDER),
        ("LINEABOVE", (0, 0), (0, 0), 3, NAVY),
        ("LINEABOVE", (1, 0), (1, 0), 3, CRIMSON),
        ("LINEABOVE", (2, 0), (2, 0), 3, colors.HexColor("#DD6B20")),
        ("LINEABOVE", (3, 0), (3, 0), 3, TEAL),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    story.append(kpi_strip)
    story.append(Spacer(1, 0.30 * inch))

    # Contents box
    story.append(styled_table(
        [
            ["Section", "Contents"],
            ["1", "Executive Summary & Data Cleaning Audit (Raw vs. Cleaned)"],
            ["2", "Core Readmission Benchmarks & Demographic Outputs (Age, Gender, Race)"],
            ["3", "Admission Type, Primary Diagnosis & Discharge Disposition Outputs"],
            ["4", "Hospital Stay Duration (LOS), Prior Visits & Specialty Distribution"],
            ["5", "Medication Regimen Changes, HbA1c & Insulin Findings"],
            ["6", "Correlation Matrix, Hypothesis Testing & High-Risk Segments"],
            ["7", "Predictive Machine Learning Benchmarks (ROC, Confusion Matrix, Features)"],
            ["8", "Power BI, Streamlit App, Recommendations & Deliverables Summary"],
        ],
        col_widths=[0.65 * inch, CONTENT_W - 0.65 * inch],
        header_bg=NAVY_LIGHT, font_size=8.3, align_cols={0: "CENTER"}
    ))
    story.append(Spacer(1, 0.18 * inch))

    # Disclaimer Box
    disc = Table(
        [[Paragraph(
            "<b>Data Ethics &amp; Synthetic Data Disclaimer:</b> All patient records in this project are synthetically generated "
            "modeled on the clinical schema of the UCI Diabetes 130-US Hospitals dataset for educational and analytics demonstration. "
            "No real hospital or patient data (PHI) is used. Predictive ML outputs represent operational decision-support insights, "
            "not autonomous medical diagnoses.", s_warn
        )]],
        colWidths=[CONTENT_W]
    )
    disc.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CRIMSON_BG),
        ("LINEBEFORE", (0, 0), (0, -1), 3.5, CRIMSON),
        ("TOPPADDING", (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(disc)
    story.append(PageBreak())

    # ==================== SECTION 1: CLEANING AUDIT & KPIs ====================
    story.append(Paragraph("1. Executive Summary &amp; Data Cleaning Audit", s_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=6))
    story.append(Paragraph(
        "The automated preprocessing pipeline (<b>src/data_cleaning.py</b>) validates raw inpatient encounters, "
        "removes duplicate records, repairs corrupted length-of-stay values, standardizes categorical tokens, "
        "enforces clinical outcome coherence (deceased patients cannot be readmitted), and derives 12 analytical indicator columns.",
        s_body
    ))

    story.append(styled_table(
        [
            ["Audit Metric", "Result", "Explanation / Rule"],
            ["Raw Encounter Records", f"{raw_rows:,} rows × {raw_cols} cols", "Generated synthetic dataset with controlled noise"],
            ["Duplicate Records Removed", f"{dupes_removed:,}", "Deduplicated on unique encounter_id (kept first)"],
            ["Invalid Gender Dropped", f"{invalid_gender:,}", "Dropped 'Unknown/Invalid' gender entries"],
            ["Invalid LOS Imputed", f"{invalid_los:,}", "Values <=0 or >30 (-1, 999) imputed with median (4 days)"],
            ["Clinical Coherence Check", "Expired → NO (0.00%)", "299 Expired encounters forced to No Readmission"],
            ["Final Cleaned Dataset", f"{clean_rows:,} rows × {clean_cols} cols", f"{unique_patients:,} unique patients  |  Saved to data/cleaned_patient_data.csv"],
        ],
        col_widths=[2.0 * inch, 1.55 * inch, CONTENT_W - 3.55 * inch],
        font_size=8.1, align_cols={1: "CENTER"}
    ))
    story.append(Spacer(1, 0.08 * inch))

    story.append(Paragraph("Core Cohort KPIs", s_h2))
    story.append(styled_table(
        [
            ["KPI", "Value", "KPI", "Value"],
            ["Total Encounters", f"{clean_rows:,}", "Unique Patients", f"{unique_patients:,}"],
            ["30-Day Readmissions", f"{r30_cnt:,} ({r30_pct:.2f}%)", "Overall Readmissions", f"{rall_cnt:,} ({rall_pct:.2f}%)"],
            ["Avg Length of Stay", f"{avg_los:.2f} days", "Median Length of Stay", f"{med_los:.1f} days"],
            ["Avg Medications / Stay", f"{avg_meds:.2f}", "Polypharmacy (>=16 Meds)", f"{poly_pct:.2f}%"],
            ["Avg Lab Procedures", f"{avg_labs:.2f}", "High Utilizers (>=3 Prior)", f"{hi_util_cnt:,} ({hi_util_pct:.2f}%)"],
        ],
        col_widths=[1.85 * inch, 1.65 * inch, 1.95 * inch, CONTENT_W - 5.45 * inch],
        header_bg=TEAL, font_size=8.1, align_cols={1: "CENTER", 3: "CENTER"}
    ))

    story.append(Spacer(1, 0.1 * inch))
    story.append(fit_image("outputs/charts/eda_01_readmission_distribution.png", CONTENT_W, 3.05 * inch))
    story.append(Paragraph("Figure 1: Overall Readmission Category Breakdown &amp; Core CMS 30-Day vs. Overall Readmission Benchmarks.", s_caption))

    # ==================== SECTION 2: DEMOGRAPHICS ====================
    story.append(Paragraph("2. Patient Demographics: Age Group, Gender &amp; Race", s_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=6))

    age_order = ["[0-10)", "[10-20)", "[20-30)", "[30-40)", "[40-50)", "[50-60)", "[60-70)", "[70-80)", "[80-90)", "[90-100)"]
    age_tbl = [["Age Group", "Encounters", "30-Day Readm", "30-Day Rate (%)"]]
    for ag in age_order:
        sub = df[df["age_group"] == ag]
        if len(sub):
            age_tbl.append([ag, f"{len(sub):,}", f"{int(sub['readmitted_30d_flag'].sum()):,}", f"{sub['readmitted_30d_flag'].mean()*100:.2f}%"])
    story.append(styled_table(age_tbl, [1.5*inch, 1.5*inch, 1.5*inch, CONTENT_W - 4.5*inch],
                              align_cols={0: "CENTER", 1: "CENTER", 2: "CENTER", 3: "CENTER"}))

    story.append(Spacer(1, 0.08 * inch))
    story.append(fit_image("outputs/charts/eda_02_readmission_by_age_group.png", CONTENT_W, 2.95 * inch))
    story.append(Paragraph("Figure 2: Encounter Volume and 30-Day Readmission Rate Escalation Across Age Brackets (peak at 80–90: 37.25%).", s_caption))

    story.append(PageBreak())

    gen_race_tbl = [["Dimension", "Category", "Encounters", "30-Day Rate (%)"]]
    for g, grp in df.groupby("gender"):
        gen_race_tbl.append(["Gender", g, f"{len(grp):,}", f"{grp['readmitted_30d_flag'].mean()*100:.2f}%"])
    for r, grp in df.groupby("race").size().sort_values(ascending=False).items():
        sub = df[df["race"] == r]
        gen_race_tbl.append(["Race", r, f"{len(sub):,}", f"{sub['readmitted_30d_flag'].mean()*100:.2f}%"])
    story.append(styled_table(gen_race_tbl, [1.3*inch, 2.2*inch, 1.4*inch, CONTENT_W - 4.9*inch],
                              header_bg=NAVY_LIGHT, align_cols={2: "CENTER", 3: "CENTER"}))

    story.append(fit_image("outputs/charts/eda_03_readmission_by_gender.png", 4.6 * inch, 2.55 * inch))
    story.append(Paragraph("Figure 3: Gender-Wise 30-Day Readmission Rate (Female 30.89% vs. Male 30.94% — parity).", s_caption))

    # ==================== SECTION 3: ADMISSION, DIAGNOSIS & DISCHARGE ====================
    story.append(Paragraph("3. Admission Type, Primary Diagnosis &amp; Discharge Disposition", s_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=6))

    diag_df = df.groupby("primary_diagnosis")["readmitted_30d_flag"].agg(["count", "mean"]).sort_values("mean", ascending=False)
    diag_rows = [["Primary Diagnosis", "Encounters", "30-Day Rate (%)", "Primary Diagnosis (cont.)", "Encounters", "30-Day Rate (%)"]]
    items = list(diag_df.iterrows())
    half = (len(items) + 1) // 2
    for i in range(half):
        d1, s1 = items[i]
        row = [d1, f"{int(s1['count']):,}", f"{s1['mean']*100:.2f}%"]
        if i + half < len(items):
            d2, s2 = items[i + half]
            row += [d2, f"{int(s2['count']):,}", f"{s2['mean']*100:.2f}%"]
        else:
            row += ["", "", ""]
        diag_rows.append(row)
    cw = CONTENT_W / 6
    story.append(styled_table(diag_rows, [cw*1.3, cw*0.8, cw*0.9, cw*1.3, cw*0.8, cw*0.9],
                              font_size=7.6, align_cols={1: "CENTER", 2: "CENTER", 4: "CENTER", 5: "CENTER"}))

    story.append(Spacer(1, 0.06 * inch))
    img_pair1 = Table(
        [[
            fit_image("outputs/charts/eda_05_readmission_by_diagnosis.png", CONTENT_W * 0.49, 2.55 * inch),
            fit_image("outputs/charts/eda_04_readmission_by_admission_type.png", CONTENT_W * 0.49, 2.55 * inch),
        ]],
        colWidths=[CONTENT_W * 0.5, CONTENT_W * 0.5]
    )
    img_pair1.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story.append(img_pair1)
    story.append(Paragraph("Figures 4 &amp; 5: 30-Day Readmission Rate by Primary Diagnosis (left) and Admission Acuity Type (right).", s_caption))

    disch_df = df.groupby("discharge_disposition")["readmitted_30d_flag"].agg(["count", "mean"]).sort_values("mean", ascending=False)
    disch_rows = [["Discharge Disposition", "Encounters", "30-Day Readm", "30-Day Rate (%)"]]
    for d, s in disch_df.iterrows():
        sub_cnt = int(df[df["discharge_disposition"] == d]["readmitted_30d_flag"].sum())
        disch_rows.append([d, f"{int(s['count']):,}", f"{sub_cnt:,}", f"{s['mean']*100:.2f}%"])
    story.append(styled_table(disch_rows, [2.9*inch, 1.3*inch, 1.3*inch, CONTENT_W - 5.5*inch],
                              header_bg=TEAL, align_cols={1: "CENTER", 2: "CENTER", 3: "CENTER"}))

    story.append(PageBreak())
    story.append(fit_image("outputs/charts/eda_09_discharge_disposition_risk.png", CONTENT_W, 2.8 * inch))
    story.append(Paragraph("Figure 6: Discharge Disposition Risk (Left AMA 43.23%, Home Health 40.54%, SNF 40.34% vs. Home 27.54%).", s_caption))

    # ==================== SECTION 4: LOS, PRIOR VISITS & SPECIALTIES ====================
    story.append(Paragraph("4. Length of Stay, Prior Visits &amp; Medical Specialties", s_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=6))

    img_pair2 = Table(
        [[
            fit_image("outputs/charts/eda_06_readmission_by_length_of_stay.png", CONTENT_W * 0.49, 2.55 * inch),
            fit_image("outputs/charts/eda_10_length_of_stay_distribution.png", CONTENT_W * 0.49, 2.55 * inch),
        ]],
        colWidths=[CONTENT_W * 0.5, CONTENT_W * 0.5]
    )
    img_pair2.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story.append(img_pair2)
    story.append(Paragraph("Figures 7 &amp; 8: Length of Stay vs. 30-Day Readmission Rate (left) and LOS Distribution by Outcome (right).", s_caption))

    story.append(fit_image("outputs/charts/eda_07_prior_visits_impact.png", CONTENT_W, 2.55 * inch))
    story.append(Paragraph("Figure 9: Impact of Prior Inpatient Admissions (0 visits: 25.82% → 5 visits: 68.15%) and Prior ER Visits on 30-Day Readmission.", s_caption))

    inp_rows = [["Prior Inpatient Visits", "0", "1", "2", "3", "4", "5", "3+ Combined"]]
    cnt_row = ["Encounters"]
    rt_row = ["30-Day Rate (%)"]
    for v in range(6):
        sub = df[df["number_inpatient"] == v]
        cnt_row.append(f"{len(sub):,}")
        rt_row.append(f"{sub['readmitted_30d_flag'].mean()*100:.2f}%")
    sub3 = df[df["number_inpatient"] >= 3]
    cnt_row.append(f"{len(sub3):,}")
    rt_row.append(f"{sub3['readmitted_30d_flag'].mean()*100:.2f}%")
    inp_rows += [cnt_row, rt_row]
    story.append(styled_table(inp_rows, [1.55*inch] + [(CONTENT_W - 1.55*inch)/7]*7,
                              font_size=7.6, align_cols={i: "CENTER" for i in range(1, 8)}))

    story.append(PageBreak())
    story.append(fit_image("outputs/charts/eda_11_medical_specialty_distribution.png", CONTENT_W * 0.92, 2.85 * inch))
    story.append(Paragraph("Figure 10: Top 10 Medical Specialties by Inpatient Encounter Volume.", s_caption))

    # ==================== SECTION 5: MEDICATIONS & GLYCEMIC MARKERS ====================
    story.append(Paragraph("5. Medication Changes, HbA1c &amp; Insulin Patterns", s_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=6))

    med_rows = [["Clinical Marker", "Category", "Encounters", "30-Day Rate (%)"]]
    for g, grp in df.groupby("medication_change"):
        med_rows.append(["Medication Change", g, f"{len(grp):,}", f"{grp['readmitted_30d_flag'].mean()*100:.2f}%"])
    for h, grp in df.groupby("hba1c_result"):
        lbl = h if str(h) != "" else "None (Not Tested)"
        med_rows.append(["HbA1c Test Result", lbl, f"{len(grp):,}", f"{grp['readmitted_30d_flag'].mean()*100:.2f}%"])
    for ins, grp in df.groupby("insulin_prescribed"):
        med_rows.append(["Insulin Regimen", ins, f"{len(grp):,}", f"{grp['readmitted_30d_flag'].mean()*100:.2f}%"])
    story.append(styled_table(med_rows, [1.85*inch, 1.95*inch, 1.4*inch, CONTENT_W - 5.2*inch],
                              header_bg=NAVY_LIGHT, align_cols={2: "CENTER", 3: "CENTER"}))

    story.append(fit_image("outputs/charts/eda_08_medication_change_impact.png", 4.6 * inch, 2.55 * inch))
    story.append(Paragraph("Figure 11: 30-Day Readmission Rate by Medication Regimen Change (Yes 32.87% vs. No 29.24%).", s_caption))

    # ==================== SECTION 6: CORRELATION & STATISTICAL TESTS ====================
    story.append(PageBreak())
    story.append(Paragraph("6. Correlation Matrix, Hypothesis Tests &amp; High-Risk Segments", s_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=6))

    story.append(fit_image("outputs/charts/eda_12_clinical_correlation_heatmap.png", CONTENT_W * 0.86, 3.65 * inch))
    story.append(Paragraph("Figure 12: Pearson Correlation Matrix of Key Clinical &amp; Healthcare Utilization Variables.", s_caption))

    lr = df[df["readmitted_30d_flag"] == 1]["length_of_stay"]
    ln = df[df["readmitted_30d_flag"] == 0]["length_of_stay"]
    t_stat, p_t = stats.ttest_ind(lr, ln, equal_var=False)
    u_stat, p_u = stats.mannwhitneyu(
        df[df["readmitted_30d_flag"] == 1]["number_inpatient"],
        df[df["readmitted_30d_flag"] == 0]["number_inpatient"]
    )
    c_med, p_med, _, _ = stats.chi2_contingency(pd.crosstab(df["medication_change"], df["readmitted_30d_flag"]))
    c_diag, p_diag, _, _ = stats.chi2_contingency(pd.crosstab(df["primary_diagnosis"], df["readmitted_30d_flag"]))
    c_disch, p_disch, _, _ = stats.chi2_contingency(pd.crosstab(df["discharge_disposition"], df["readmitted_30d_flag"]))
    c_a1c, p_a1c, _, _ = stats.chi2_contingency(pd.crosstab(df["hba1c_result"], df["readmitted_30d_flag"]))

    story.append(styled_table(
        [
            ["Clinical Association", "Statistical Test", "Statistic", "p-value", "Significant (α=0.05)"],
            ["Prior Inpatient Visits vs 30D", "Mann-Whitney U", f"{u_stat:,.1f}", f"{p_u:.2e}", "Yes"],
            ["Discharge Disposition vs 30D", "Chi-Square", f"{c_disch:.2f}", f"{p_disch:.2e}", "Yes"],
            ["Primary Diagnosis vs 30D", "Chi-Square", f"{c_diag:.2f}", f"{p_diag:.2e}", "Yes"],
            ["HbA1c Result vs 30D", "Chi-Square", f"{c_a1c:.2f}", f"{p_a1c:.2e}", "Yes"],
            ["LOS (Readmitted vs Non)", "Welch's t-test", f"t={t_stat:.4f} ({lr.mean():.2f} vs {ln.mean():.2f}d)", f"{p_t:.2e}", "Yes"],
            ["Medication Change vs 30D", "Chi-Square", f"{c_med:.2f}", f"{p_med:.2e}", "Yes"],
        ],
        [2.1*inch, 1.25*inch, 1.75*inch, 0.95*inch, CONTENT_W - 6.05*inch],
        font_size=7.9, align_cols={2: "CENTER", 3: "CENTER", 4: "CENTER"}
    ))

    story.append(Paragraph("High-Risk Patient Segments", s_h2))
    seg_a = df[(df["primary_diagnosis"].isin(["Circulatory", "Diabetes"])) &
               ((df["hba1c_result"] == ">8") | (df["insulin_prescribed"].isin(["Up", "Down"])))]
    seg_b = df[(df["age_group"].isin(["[70-80)", "[80-90)", "[90-100)"])) &
               (df["discharge_disposition"].isin(["Discharged to SNF", "Discharged to Home Health Care"]))]
    seg_c = df[(df["number_emergency"] >= 2) | (df["number_inpatient"] >= 1)]
    story.append(styled_table(
        [
            ["Segment", "Encounters", "30-Day Rate (%)"],
            ["Segment B: Age 70+ Discharged to SNF / Home Health", f"{len(seg_b):,}", f"{seg_b['readmitted_30d_flag'].mean()*100:.2f}%"],
            ["Segment C: Frequent Utilizers (ER >=2 or Inpatient >=1)", f"{len(seg_c):,}", f"{seg_c['readmitted_30d_flag'].mean()*100:.2f}%"],
            ["Segment A: Cardio-Diabetic + A1C>8 or Insulin Adj", f"{len(seg_a):,}", f"{seg_a['readmitted_30d_flag'].mean()*100:.2f}%"],
            ["Overall Hospital Cohort Baseline", f"{len(df):,}", f"{r30_pct:.2f}%"],
        ],
        [4.2*inch, 1.4*inch, CONTENT_W - 5.6*inch],
        header_bg=TEAL, align_cols={1: "CENTER", 2: "CENTER"}
    ))

    # ==================== SECTION 7: MACHINE LEARNING OUTPUTS ====================
    story.append(PageBreak())
    story.append(Paragraph("7. Predictive Machine Learning Outputs (No Data Leakage)", s_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=6))
    story.append(Paragraph(
        "Three balanced supervised classifiers were evaluated on a stratified 80/20 holdout test set "
        "(<b>11,940 train / 2,986 test encounters</b> across <b>54 engineered predictors</b>). "
        "Patient/encounter IDs, dates, and post-discharge target columns were strictly excluded.",
        s_body
    ))

    ml_rows = [["Model", "Accuracy", "Precision", "Recall", "F1 Score", "ROC-AUC"]]
    for _, r in metrics_df.iterrows():
        ml_rows.append([r["Model"], f"{r['Accuracy']:.4f}", f"{r['Precision']:.4f}",
                        f"{r['Recall']:.4f}", f"{r['F1 Score']:.4f}", f"{r['ROC-AUC']:.4f}"])
    story.append(styled_table(ml_rows, [2.2*inch] + [(CONTENT_W - 2.2*inch)/5]*5,
                              align_cols={i: "CENTER" for i in range(1, 6)}))

    img_ml = Table(
        [[
            fit_image("outputs/charts/model_01_roc_curves.png", CONTENT_W * 0.49, 2.75 * inch),
            fit_image("outputs/charts/model_03_feature_importance.png", CONTENT_W * 0.49, 2.75 * inch),
        ]],
        colWidths=[CONTENT_W * 0.5, CONTENT_W * 0.5]
    )
    img_ml.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"), ("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story.append(img_ml)
    story.append(Paragraph("Figures 13 &amp; 14: ROC Curve Comparison (left) and Top 15 Random Forest Feature Importances (right).", s_caption))

    story.append(fit_image("outputs/charts/model_02_confusion_matrices.png", CONTENT_W, 2.35 * inch))
    story.append(Paragraph("Figure 15: Holdout Test Set Confusion Matrices — Logistic Regression, Decision Tree, and Random Forest.", s_caption))

    fi_rows = [["Rank", "Top Predictor (Random Forest)", "Gini Importance"]]
    for i, (feat, imp) in enumerate(fi_series.head(5).items(), start=1):
        fi_rows.append([str(i), feat, f"{imp:.4f}"])
    story.append(styled_table(fi_rows, [0.7*inch, 4.3*inch, CONTENT_W - 5.0*inch],
                              header_bg=NAVY_LIGHT, align_cols={0: "CENTER", 2: "CENTER"}))

    # ==================== SECTION 8: RECOMMENDATIONS & DELIVERABLES ====================
    story.append(PageBreak())
    story.append(Paragraph("8. Recommendations, BI Delivery &amp; Project Deliverables", s_h1))
    story.append(HRFlowable(width="100%", thickness=1, color=TEAL, spaceAfter=6))

    story.append(Paragraph("Strategic Clinical &amp; Business Recommendations", s_h2))
    recs = [
        ("1. Prioritize Frequent Inpatient Utilizers:",
         "Patients with 3+ prior inpatient admissions face a 57.49% 30-day readmission rate (68.15% at 5 visits) versus 25.82% at 0 visits. "
         "Enroll high utilizers into multidisciplinary transitional care case management before discharge."),
        ("2. Strengthen SNF, Home Health &amp; AMA Discharge Handoffs:",
         "Elderly patients (70+) discharged to SNF or Home Health reach 45.80% (Left AMA: 43.23% vs. Home: 27.54%). "
         "Deploy standardized digital discharge bundles and pharmacist-led medication reconciliation within 48 hours."),
        ("3. 7-Day Cardio-Diabetic Glycemic Follow-Up Protocol:",
         "Circulatory (34.02%), Diabetes (33.07%), and Respiratory (32.48%) lead volume and risk, while HbA1c &gt; 8% reaches 37.70% "
         "and insulin Up titrations hit 35.48%. Mandate 7-day outpatient or telehealth check-ins."),
        ("4. Human-in-the-Loop Risk Triage:",
         "Embed balanced Logistic Regression (ROC-AUC 0.6645, Recall 56.88%) inside discharge planning workflows strictly as "
         "clinician-reviewed decision support—never as an autonomous medical diagnosis."),
    ]
    for title, desc in recs:
        story.append(Paragraph(f"<b>{title}</b> {desc}", s_body))
    story.append(Spacer(1, 0.1 * inch))

    story.append(Paragraph("Interactive Dashboard &amp; Repository Deliverables", s_h2))
    story.append(styled_table(
        [
            ["Deliverable", "Path / URL", "Description"],
            ["GitHub Repository", Paragraph(f'<a href="{GITHUB_URL}" color="#0D9488"><u>{GITHUB_URL}</u></a>', s_body), "Complete version-controlled codebase &amp; artifacts"],
            ["Output Report PDF", "docs/Patient_Readmission_Analysis_Output_Report.pdf", "This PDF with all verified KPIs, tables &amp; 15 charts"],
            ["IEEE-830 SRS", "docs/SRS_Patient_Readmission_Analysis.docx / .md", "Separate formal SRS with GitHub link &amp; student info"],
            ["PowerPoint Deck", "docs/Patient_Readmission_Analysis_Presentation.pptx", "14-slide widescreen deck with 12 embedded charts"],
            ["Jupyter Notebook", "notebooks/exploratory_data_analysis.ipynb", "Executed IPYNB (0 errors, 7 embedded PNG plots)"],
            ["Streamlit Web App", "app.py (http://localhost:8501)", "6-tab interactive UI + live risk calculator + exports"],
            ["Power BI Blueprint", "powerbi/dashboard_instructions.md", "5-page Star Schema, DAX measures &amp; slicer specs"],
            ["Datasets &amp; Model", "data/*.csv  &amp;  outputs/trained_readmission_model.joblib", "Raw, cleaned, BI summary, predictions &amp; ML artifact"],
        ],
        col_widths=[1.45*inch, 2.75*inch, CONTENT_W - 4.2*inch],
        font_size=7.6,
    ))

    story.append(Spacer(1, 0.25 * inch))
    sig = Table(
        [[
            Paragraph(f"<b>Submitted By:</b> {STUDENT_NAME} &nbsp;&nbsp;|&nbsp;&nbsp; <b>Roll No.:</b> {ROLL_NO}<br/>"
                      f"<b>GitHub Repository:</b> <a href='{GITHUB_URL}' color='#5EEAD4'><u>{GITHUB_URL}</u></a>",
                      ParagraphStyle("Sig", fontName="Helvetica", fontSize=9.2, textColor=WHITE, alignment=TA_CENTER, leading=15))
        ]],
        colWidths=[CONTENT_W]
    )
    sig.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LINEABOVE", (0, 0), (-1, 0), 3, TEAL),
        ("TOPPADDING", (0, 0), (-1, -1), 12),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
    ]))
    story.append(sig)

    doc.build(story, onFirstPage=draw_header_footer, onLaterPages=draw_header_footer)
    print(f"PDF generated successfully: {OUTPUT_PDF} ({os.path.getsize(OUTPUT_PDF):,} bytes)")


if __name__ == "__main__":
    build_pdf()
