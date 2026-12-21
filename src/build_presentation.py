"""
Generates a polished, widescreen (16:9) executive PowerPoint presentation:
    docs/Patient_Readmission_Analysis_Presentation.pptx

14 structured healthcare slides with embedded real charts (aspect-ratio preserved),
verified dataset & ML metrics, KPI cards, architecture flow, recommendations,
synthetic data ethics note, GitHub link, and Excel right-corner details placeholder.
"""

import os
from datetime import datetime
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

OUTPUT_PATH = os.path.join("docs", "Patient_Readmission_Analysis_Presentation.pptx")
GITHUB_URL = "https://github.com/rishabhk45/HCL-TECH26"
DATE_STR = datetime.now().strftime("%d %B %Y")

# Healthcare Executive Color Palette
NAVY = RGBColor(0x0F, 0x2A, 0x4A)
NAVY_DARK = RGBColor(0x09, 0x1B, 0x30)
TEAL = RGBColor(0x0D, 0x94, 0x88)
BLUE = RGBColor(0x25, 0x63, 0xEB)
CRIMSON = RGBColor(0xDC, 0x26, 0x26)
AMBER = RGBColor(0xDD, 0x6B, 0x20)
SLATE_BG = RGBColor(0xF4, 0xF7, 0xFA)
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
TEXT_DARK = RGBColor(0x1E, 0x29, 0x3B)
TEXT_MUTED = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL_LIGHT = RGBColor(0x5E, 0xEA, 0xD4)

FONT = "Calibri"


def set_bg(slide, color: RGBColor):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, left, top, width, height, fill_color=CARD_BG, border_color=None, border_pt=1.0, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill_color
    if border_color:
        shp.line.color.rgb = border_color
        shp.line.width = Pt(border_pt)
    else:
        shp.line.fill.background()
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.06
    return shp


def add_text(slide, left, top, width, height, text, size=12, color=TEXT_DARK, bold=False, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_bullets(slide, left, top, width, height, items, size=12.5, color=TEXT_DARK, space_after=8):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            r_b = p.add_run()
            r_b.text = "• " + item[0] + " "
            r_b.font.name = FONT
            r_b.font.size = Pt(size)
            r_b.font.bold = True
            r_b.font.color.rgb = NAVY
            r_t = p.add_run()
            r_t.text = item[1]
            r_t.font.name = FONT
            r_t.font.size = Pt(size)
            r_t.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = "• " + item
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return tb


def add_header_footer(slide, title: str, subtitle: str, page_num: int, total_pages: int):
    set_bg(slide, SLATE_BG)
    # Top Navy Bar
    add_rect(slide, 0, 0, 13.333, 1.05, fill_color=NAVY)
    add_rect(slide, 0, 1.05, 13.333, 0.06, fill_color=TEAL)
    add_text(slide, 0.55, 0.16, 11.5, 0.50, title, size=23, color=WHITE, bold=True)
    add_text(slide, 0.55, 0.62, 11.5, 0.32, subtitle, size=11.5, color=TEAL_LIGHT)
    # Footer
    add_rect(slide, 0, 7.12, 13.333, 0.38, fill_color=RGBColor(0xE2, 0xE8, 0xF0))
    add_text(slide, 0.55, 7.16, 9.5, 0.28,
             f"Patient Readmission Analysis – Healthcare Intelligence System  |  HCL Tech Submission  |  {GITHUB_URL}",
             size=8.5, color=TEXT_MUTED)
    add_text(slide, 11.5, 7.16, 1.3, 0.28, f"Slide {page_num} / {total_pages}",
             size=8.5, color=NAVY, bold=True, align=PP_ALIGN.RIGHT)


def add_fitted_image(slide, img_path: str, left: float, top: float, max_w: float, max_h: float):
    """Places an image inside (left, top, max_w, max_h) preserving exact aspect ratio."""
    if not os.path.exists(img_path):
        add_rect(slide, left, top, max_w, max_h, fill_color=CARD_BG, border_color=CRIMSON)
        add_text(slide, left + 0.2, top + max_h / 2 - 0.2, max_w - 0.4, 0.4,
                 f"Missing image: {img_path}", size=10, color=CRIMSON, align=PP_ALIGN.CENTER)
        return
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    # Clean white frame behind chart
    add_rect(slide, x - 0.06, y - 0.06, w + 0.12, h + 0.12, fill_color=CARD_BG, border_color=BORDER, border_pt=0.75)
    slide.shapes.add_picture(img_path, Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def add_kpi_card(slide, left, top, width, height, label, value, subtext, accent=NAVY):
    add_rect(slide, left, top, width, height, fill_color=CARD_BG, border_color=BORDER, border_pt=0.9, rounded=True)
    add_rect(slide, left, top, width, 0.08, fill_color=accent)
    add_text(slide, left + 0.12, top + 0.18, width - 0.24, 0.30, label.upper(),
             size=9.5, color=TEXT_MUTED, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, left + 0.10, top + 0.48, width - 0.20, 0.55, value,
             size=24, color=accent, bold=True, align=PP_ALIGN.CENTER)
    add_text(slide, left + 0.10, top + 1.05, width - 0.20, 0.30, subtext,
             size=9, color=TEXT_MUTED, align=PP_ALIGN.CENTER)


def add_table(slide, left, top, width, height, headers, rows, col_ratios=None, font_size=10):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    if col_ratios:
        total = sum(col_ratios)
        for i, r in enumerate(col_ratios):
            tbl.columns[i].width = Inches(width * r / total)
    for c, h in enumerate(headers):
        cell = tbl.cell(0, c)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT
        run = p.add_run()
        run.text = str(h)
        run.font.name = FONT
        run.font.size = Pt(font_size)
        run.font.bold = True
        run.font.color.rgb = WHITE
    for r_idx, row in enumerate(rows):
        bg = CARD_BG if r_idx % 2 == 0 else RGBColor(0xEB, 0xF1, 0xF7)
        for c, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c > 0 else PP_ALIGN.LEFT
            run = p.add_run()
            run.text = str(val)
            run.font.name = FONT
            run.font.size = Pt(font_size)
            run.font.color.rgb = TEXT_DARK
            if c == 0:
                run.font.bold = True
    return tbl_shape


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 14

    # ==================== SLIDE 1: COVER ====================
    s = prs.slides.add_slide(blank)
    set_bg(s, NAVY)
    add_rect(s, 0, 0, 0.35, 7.5, fill_color=TEAL)
    add_rect(s, 0.35, 0, 12.983, 0.12, fill_color=TEAL_LIGHT)

    add_text(s, 0.9, 1.15, 11.5, 0.4, "HCL TECH PROJECT SUBMISSION  •  HEALTHCARE DATA ANALYTICS",
             size=13, color=TEAL_LIGHT, bold=True)
    add_text(s, 0.9, 1.75, 11.5, 1.5, "Patient Readmission Analysis\nHealthcare Intelligence System",
             size=42, color=WHITE, bold=True)
    add_text(s, 0.9, 3.55, 10.8, 0.85,
             "End-to-End Inpatient Readmission Analytics, Statistical Validation, Leakage-Free Machine Learning,\nPower BI Dashboard Blueprint & Interactive Streamlit Decision-Support App",
             size=16, color=RGBColor(0xCB, 0xD5, 0xE1))

    # Info card on bottom right for Excel right-corner details
    add_rect(s, 0.9, 4.9, 11.5, 1.75, fill_color=NAVY_DARK, border_color=TEAL, border_pt=1.2, rounded=True)
    add_text(s, 1.2, 5.05, 5.6, 0.35, "PROJECT METADATA & SUBMISSION", size=10.5, color=TEAL_LIGHT, bold=True)
    add_text(s, 1.2, 5.42, 5.6, 1.05,
             f"Date: {DATE_STR}\nGitHub: {GITHUB_URL}\nStack: Python • Pandas • Scikit-learn • Streamlit • Power BI • Jupyter",
             size=12, color=WHITE)
    add_text(s, 7.1, 5.05, 5.0, 0.35, "TEAM DETAILS (FROM EXCEL RIGHT CORNER)", size=10.5, color=TEAL_LIGHT, bold=True)
    add_text(s, 7.1, 5.42, 5.0, 1.05,
             "Name(s): [Add from Excel file]\nRoll No. / ID: [Add from Excel file]\nBatch / Mentor: [Add from Excel file]",
             size=12, color=RGBColor(0xE2, 0xE8, 0xF0))

    # ==================== SLIDE 2: PROBLEM STATEMENT & OBJECTIVES ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Problem Statement & Project Objectives",
                      "Addressing unplanned 30-day hospital readmissions under CMS HRRP benchmarks", 2, TOTAL)

    add_rect(s, 0.55, 1.35, 5.95, 5.45, fill_color=CARD_BG, border_color=BORDER, rounded=True)
    add_rect(s, 0.55, 1.35, 5.95, 0.52, fill_color=NAVY)
    add_text(s, 0.78, 1.44, 5.5, 0.35, "Why Readmissions Matter", size=14, color=WHITE, bold=True)
    add_bullets(s, 0.78, 2.05, 5.45, 4.4, [
        ("Financial Penalties:", "Under CMS HRRP, hospitals face reimbursement penalties for elevated 30-day readmissions."),
        ("Patient Safety:", "Early readmissions signal gaps in discharge planning, medication reconciliation, and outpatient follow-up."),
        ("Resource Strain:", "Repeat admissions consume inpatient beds, nursing capacity, and ER bandwidth."),
        ("Actionable Gap:", "Hospitals need unified KPI surveillance plus clinician-ready risk triage—not static spreadsheets."),
    ], size=13, space_after=14)

    add_rect(s, 6.82, 1.35, 5.95, 5.45, fill_color=CARD_BG, border_color=BORDER, rounded=True)
    add_rect(s, 6.82, 1.35, 5.95, 0.52, fill_color=TEAL)
    add_text(s, 7.05, 1.44, 5.5, 0.35, "Deliverable Objectives", size=14, color=WHITE, bold=True)
    add_bullets(s, 7.05, 2.05, 5.45, 4.4, [
        ("Data Engineering:", "Build an auditable Python preprocessing pipeline converting noisy encounters into BI-ready CSVs."),
        ("12-Point EDA:", "Quantify readmission drivers across demographics, diagnoses, stay duration, visits & medications."),
        ("Statistical Rigor:", "Validate differences using Mann-Whitney U, Welch's t-test & Chi-Square testing."),
        ("Predictive ML:", "Benchmark 3 classifiers without target leakage as discharge decision-support tools."),
        ("BI & Product UI:", "Deliver a 5-page Power BI blueprint, live 6-tab Streamlit app & executed Jupyter Notebook."),
    ], size=12.5, space_after=11)

    # ==================== SLIDE 3: ARCHITECTURE & TECH STACK ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "System Architecture & Technology Stack",
                      "Modular, reproducible end-to-end pipeline orchestrated by main.py", 3, TOTAL)

    stages = [
        ("1. Data Gen", "data_generation.py\n15,042 raw rows\n(noise injected)", NAVY),
        ("2. Cleaning", "data_cleaning.py\n14,926 × 38 clean\n(IQR & coherence)", TEAL),
        ("3. Features", "feature_engineering.py\n54 predictors\n(no leakage)", BLUE),
        ("4. EDA & Stats", "eda.py & analysis.py\n12 PNGs + Tests\n+ Summary CSV", NAVY),
        ("5. ML Models", "model_training.py\nLR / DT / RF\n+ .joblib + ROC", CRIMSON),
        ("6. BI & App", "Streamlit + Power BI\n+ Executed IPYNB\n+ SRS + PPTX", TEAL),
    ]
    w_box, gap = 1.92, 0.16
    start_x = 0.50
    for i, (stitle, sdesc, clr) in enumerate(stages):
        x = start_x + i * (w_box + gap)
        add_rect(s, x, 1.55, w_box, 1.85, fill_color=CARD_BG, border_color=clr, border_pt=1.5, rounded=True)
        add_rect(s, x, 1.55, w_box, 0.48, fill_color=clr)
        add_text(s, x + 0.08, 1.63, w_box - 0.16, 0.32, stitle, size=12, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
        add_text(s, x + 0.10, 2.15, w_box - 0.20, 1.1, sdesc, size=10.5, color=TEXT_DARK, align=PP_ALIGN.CENTER)
        if i < len(stages) - 1:
            arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + w_box + 0.02), Inches(2.35), Inches(0.12), Inches(0.24))
            arr.fill.solid()
            arr.fill.fore_color.rgb = TEXT_MUTED
            arr.line.fill.background()

    # Tech Stack Table
    add_table(s, 0.55, 3.85, 12.23, 2.7,
              ["Layer", "Technologies Used", "Role in Project"],
              [
                  ["Core Programming & Data", "Python 3.14, Pandas 3.1, NumPy 2.5, SciPy 1.18", "Pipeline orchestration, cleaning, aggregations & hypothesis testing"],
                  ["Visualization", "Matplotlib 3.11, Seaborn 0.13, Plotly 7.1", "15 high-res static charts + interactive browser visuals"],
                  ["Machine Learning", "Scikit-learn 1.9, Joblib", "Balanced LR / DT / RF training, evaluation & model persistence"],
                  ["BI & Web Delivery", "Power BI Desktop (DAX), Streamlit 1.67, Jupyter", "5-page BI blueprint, live 6-tab app & executed IPYNB notebook"],
                  ["Documentation & SCM", "Git, GitHub, python-docx, python-pptx", "Version control, IEEE-830 SRS (.docx/.md) & executive deck"],
              ],
              col_ratios=[2.4, 4.3, 5.5], font_size=11)

    # ==================== SLIDE 4: DATASET & CLEANING AUDIT ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Dataset Profile & Data Cleaning Audit",
                      "Synthetic cohort modeled on UCI Diabetes 130-US Hospitals (never presented as real hospital data)", 4, TOTAL)

    add_kpi_card(s, 0.55, 1.35, 2.85, 1.45, "Raw Encounters", "15,042", "26 raw columns (noise injected)", NAVY)
    add_kpi_card(s, 3.68, 1.35, 2.85, 1.45, "Duplicates Removed", "42", "By unique encounter_id", AMBER)
    add_kpi_card(s, 6.81, 1.35, 2.85, 1.45, "Invalid Rows Fixed", "74 / 15", "74 gender dropped • 15 LOS imputed", CRIMSON)
    add_kpi_card(s, 9.94, 1.35, 2.85, 1.45, "Cleaned Dataset", "14,926", "38 columns • 8,088 unique patients", TEAL)

    add_table(s, 0.55, 3.15, 7.6, 3.35,
              ["Cleaning Step", "Action Implemented", "Why Required"],
              [
                  ["Deduplication", "Dropped 42 duplicate encounter_id rows", "Prevents double-counting KPIs & readmissions"],
                  ["Column Standardization", "Mapped to snake_case (e.g., diag_1 → primary_diagnosis)", "Consistent BI / SQL / ML schema"],
                  ["Categorical Cleanup", "Unified casing; '?' & 'Missing' → explicit categories", "Eliminates split bars & silent nulls"],
                  ["Gender Validation", "Dropped 74 'Unknown/Invalid' records", "Ensures clean demographic comparisons"],
                  ["LOS Anomaly Repair", "Imputed 15 invalid values (-1, 999) with median (4d)", "Prevents skewed averages & regression bias"],
                  ["Clinical Coherence", "Expired patients forced to readmitted = NO (0.0%)", "Deceased patients cannot be readmitted"],
              ],
              col_ratios=[2.0, 2.9, 2.7], font_size=10)

    add_rect(s, 8.45, 3.15, 4.33, 3.35, fill_color=CARD_BG, border_color=TEAL, border_pt=1.2, rounded=True)
    add_rect(s, 8.45, 3.15, 4.33, 0.45, fill_color=TEAL)
    add_text(s, 8.65, 3.22, 3.95, 0.3, "12 Derived Clinical Columns", size=12, color=WHITE, bold=True)
    add_bullets(s, 8.65, 3.72, 3.95, 2.65, [
        "readmitted_30d_flag (CMS binary target)",
        "readmitted_overall_flag",
        "readmission_category (3-class label)",
        "total_prior_visits (OP + ER + IP)",
        "high_utilizer_flag (>=3 prior visits)",
        "polypharmacy_flag (>=16 meds)",
        "los_category & age_midpoint",
        "glycemic_control_status & year_month",
    ], size=10.5, space_after=6)

    # ==================== SLIDE 5: EXECUTIVE KPIs ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Executive Readmission Overview",
                      "Core inpatient performance metrics (2025-01-01 to 2026-03-26 synthetic cohort)", 5, TOTAL)

    add_kpi_card(s, 0.55, 1.35, 2.85, 1.42, "30-Day Readmission Rate", "30.91%", "4,614 encounters (Target <18%)", CRIMSON)
    add_kpi_card(s, 3.68, 1.35, 2.85, 1.42, "Overall Readmission Rate", "68.46%", "10,218 total returns", AMBER)
    add_kpi_card(s, 6.81, 1.35, 2.85, 1.42, "Average Length of Stay", "4.47 d", "Median: 4.0 days", TEAL)
    add_kpi_card(s, 9.94, 1.35, 2.85, 1.42, "Avg Medications / Labs", "16.0 / 43.1", "53.77% polypharmacy (>=16)", NAVY)

    add_fitted_image(s, "outputs/charts/eda_01_readmission_distribution.png", 0.60, 3.05, 12.1, 3.85)

    # ==================== SLIDE 6: DEMOGRAPHICS ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Patient Demographics & Specialty Mix",
                      "Elderly patients drive the sharpest readmission escalation; gender rates are nearly identical", 6, TOTAL)

    add_fitted_image(s, "outputs/charts/eda_02_readmission_by_age_group.png", 0.55, 1.35, 7.3, 4.95)
    add_fitted_image(s, "outputs/charts/eda_11_medical_specialty_distribution.png", 8.05, 1.35, 4.75, 3.30)

    add_rect(s, 8.05, 4.82, 4.75, 1.98, fill_color=CARD_BG, border_color=NAVY, rounded=True)
    add_text(s, 8.25, 4.92, 4.35, 0.3, "Key Demographic Takeaways", size=12, color=NAVY, bold=True)
    add_bullets(s, 8.25, 5.26, 4.35, 1.45, [
        ("Age 70-89 Peak:", "35.37% (70-80) & 37.25% (80-90) vs 28.10% (40-50)."),
        ("Gender Parity:", "Female 30.89% vs Male 30.94% (no disparity)."),
        ("Top Specialties:", "Internal Medicine (3,855) & Cardiology (2,372)."),
    ], size=10.5, space_after=5)

    # ==================== SLIDE 7: DIAGNOSIS & ADMISSION ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Clinical Drivers: Diagnosis & Admission Type",
                      "Circulatory, Diabetes, and Respiratory lead both inpatient volume and 30-day return rates", 7, TOTAL)

    add_fitted_image(s, "outputs/charts/eda_05_readmission_by_diagnosis.png", 0.55, 1.40, 6.2, 4.55)
    add_fitted_image(s, "outputs/charts/eda_04_readmission_by_admission_type.png", 6.95, 1.40, 5.85, 4.55)

    add_rect(s, 0.55, 6.12, 12.25, 0.80, fill_color=CARD_BG, border_color=TEAL, rounded=True)
    add_text(s, 0.80, 6.26, 11.75, 0.52,
             "Verified Findings: Circulatory (34.02%, n=4,486), Diabetes (33.07%, n=3,266) & Respiratory (32.48%, n=2,103) significantly exceed "
             "Digestive (26.33%) & Neoplasms (24.89%) [Chi-Square = 89.21, p = 6.73e-16].  Admission types show narrow spread: Elective 31.58%, Urgent 30.68%, Emergency 30.62%.",
             size=11, color=TEXT_DARK)

    # ==================== SLIDE 8: LOS & DISCHARGE DISPOSITION ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Hospital Stay Duration & Discharge Disposition",
                      "Longer stays and post-acute transitions strongly elevate 30-day readmission vulnerability", 8, TOTAL)

    add_fitted_image(s, "outputs/charts/eda_06_readmission_by_length_of_stay.png", 0.55, 1.40, 6.15, 4.35)
    add_fitted_image(s, "outputs/charts/eda_09_discharge_disposition_risk.png", 6.90, 1.40, 5.90, 4.35)

    add_rect(s, 0.55, 5.95, 12.25, 0.95, fill_color=CARD_BG, border_color=CRIMSON, rounded=True)
    add_text(s, 0.80, 6.08, 11.75, 0.70,
             "Discharge Risk Gap: Left AMA (43.23%), Home Health Care (40.54%), and SNF (40.34%) are ~13–16 pts higher than Routine Home discharge (27.54%) "
             "[Chi-Square = 368.10, p = 1.64e-75].\nLength of Stay: 1–2 Days = 29.54% vs 9+ Days = 35.85%  |  Readmitted mean LOS = 4.63 d vs Non-readmitted = 4.39 d  [Welch's t = 4.71, p = 2.46e-06].",
             size=11, color=TEXT_DARK)

    # ==================== SLIDE 9: PRIOR VISITS & MEDICATION ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Prior Utilization & Glycemic / Medication Patterns",
                      "Previous inpatient admissions represent the single strongest risk predictor in the cohort", 9, TOTAL)

    add_fitted_image(s, "outputs/charts/eda_07_prior_visits_impact.png", 0.55, 1.38, 7.65, 3.85)
    add_fitted_image(s, "outputs/charts/eda_08_medication_change_impact.png", 8.40, 1.38, 4.38, 3.85)

    add_table(s, 0.55, 5.45, 12.23, 1.45,
              ["Clinical Factor", "Lowest-Risk Group", "Highest-Risk Group", "Risk Lift / Test"],
              [
                  ["Prior Inpatient Visits", "0 visits → 25.82% (n=10,153)", "3+ visits → 57.49% | 5 visits → 68.15%", "MWU p = 1.94e-106"],
                  ["Medication Change", "No change → 29.24%", "Changed → 32.87%", "Chi-Sq 22.79 (p = 1.81e-06)"],
                  ["HbA1c / Insulin", "HbA1c >7 → 27.49% | Steady → 29.83%", "HbA1c >8 → 37.70% | Insulin Up → 35.48%", "Chi-Sq 26.71 (p = 1.58e-06)"],
              ],
              col_ratios=[2.3, 3.5, 3.9, 2.5], font_size=10)

    # ==================== SLIDE 10: CORRELATION & STATISTICAL TESTS ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Correlation Analysis & Hypothesis Validation",
                      "All six primary clinical associations pass formal statistical testing at alpha = 0.05", 10, TOTAL)

    add_fitted_image(s, "outputs/charts/eda_12_clinical_correlation_heatmap.png", 0.55, 1.35, 6.25, 5.50)

    add_table(s, 7.05, 1.45, 5.75, 3.35,
              ["Variable vs 30D Flag", "Test", "Statistic", "p-value"],
              [
                  ["Prior Inpatient Visits", "Mann-Whitney U", "28,183,560", "1.94e-106"],
                  ["Discharge Disposition", "Chi-Square", "368.10", "1.64e-75"],
                  ["Primary Diagnosis", "Chi-Square", "89.21", "6.73e-16"],
                  ["HbA1c Result", "Chi-Square", "26.71", "1.58e-06"],
                  ["Length of Stay", "Welch's t-test", "4.7148", "2.46e-06"],
                  ["Medication Change", "Chi-Square", "22.79", "1.81e-06"],
              ],
              col_ratios=[1.85, 1.3, 1.15, 1.0], font_size=9.5)

    add_rect(s, 7.05, 5.05, 5.75, 1.75, fill_color=CARD_BG, border_color=TEAL, rounded=True)
    add_text(s, 7.25, 5.16, 5.35, 0.30, "High-Risk Patient Segments Identified", size=12, color=TEAL, bold=True)
    add_bullets(s, 7.25, 5.50, 5.35, 1.25, [
        ("Age 70+ SNF/Home Health (n=1,201):", "45.80% 30-day rate"),
        ("Frequent Utilizers ER>=2 or IP>=1 (n=5,730):", "40.59% 30-day rate"),
        ("Cardio-Diabetic A1C>8/Insulin Adj (n=2,234):", "38.50% 30-day rate"),
    ], size=10.5, space_after=6)

    # ==================== SLIDE 11: MACHINE LEARNING BENCHMARK ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Predictive Modeling Benchmark (No Data Leakage)",
                      "Stratified 80/20 split (11,940 train / 2,986 test) across 54 engineered clinical predictors", 11, TOTAL)

    add_table(s, 0.55, 1.35, 12.23, 1.75,
              ["Supervised Model (class_weight='balanced')", "Accuracy", "Precision", "Recall", "F1 Score", "ROC-AUC"],
              [
                  ["Logistic Regression", "0.6390", "0.4357", "0.5688 ★", "0.4934 ★", "0.6645 ★"],
                  ["Decision Tree (max_depth=6)", "0.6507 ★", "0.4339", "0.4269", "0.4304", "0.6399"],
                  ["Random Forest (120 trees, depth=10)", "0.6433", "0.4304", "0.4756", "0.4519", "0.6520"],
              ],
              col_ratios=[3.8, 1.6, 1.6, 1.6, 1.6, 1.6], font_size=11)

    add_fitted_image(s, "outputs/charts/model_01_roc_curves.png", 0.55, 3.30, 5.95, 3.65)
    add_fitted_image(s, "outputs/charts/model_03_feature_importance.png", 6.75, 3.30, 6.03, 3.65)

    # ==================== SLIDE 12: DASHBOARDS (POWER BI + STREAMLIT) ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Interactive BI Dashboards & Decision Support",
                      "Dual delivery via 5-page Power BI Desktop Blueprint & live 6-tab Streamlit Web App", 12, TOTAL)

    add_rect(s, 0.55, 1.38, 5.95, 5.40, fill_color=CARD_BG, border_color=NAVY, border_pt=1.2, rounded=True)
    add_rect(s, 0.55, 1.38, 5.95, 0.50, fill_color=NAVY)
    add_text(s, 0.78, 1.47, 5.5, 0.34, "Power BI Dashboard (5 Pages + DAX)", size=13.5, color=WHITE, bold=True)
    add_bullets(s, 0.78, 2.04, 5.45, 4.5, [
        ("Page 1 – Executive Overview:", "6 KPI cards, monthly readmission trends, donut breakdown, admission acuity bars."),
        ("Page 2 – Patient Demographics:", "Age curve, gender rate, race treemap, top medical specialties."),
        ("Page 3 – Hospital Performance:", "LOS distribution, discharge destination risk, prior ER & inpatient escalations."),
        ("Page 4 – Clinical Insights:", "Diagnosis bars, med changes, HbA1c × Insulin heatmap, risk segments."),
        ("Page 5 – Advanced Analytics:", "Feature importance, ML benchmark matrix, actual vs predicted tiers."),
        ("Star Schema & Slicers:", "fact_encounters + analytics_summary + model_predictions with 6 global slicers."),
    ], size=11.5, space_after=10)

    add_rect(s, 6.82, 1.38, 5.95, 5.40, fill_color=CARD_BG, border_color=TEAL, border_pt=1.2, rounded=True)
    add_rect(s, 6.82, 1.38, 5.95, 0.50, fill_color=TEAL)
    add_text(s, 7.05, 1.47, 5.5, 0.34, "Streamlit Web App (app.py @ localhost:8501)", size=13.5, color=WHITE, bold=True)
    add_bullets(s, 7.05, 2.04, 5.45, 4.5, [
        ("Dynamic Surveillance Filters:", "Real-time filtering by Date, Age, Gender, Diagnosis, Admission Type & Discharge."),
        ("Interactive Plotly Charts:", "Hover tooltips, dual-axis trends, and responsive KPI cards."),
        ("Patient Risk Calculator:", "Clinician-facing discharge scoring tool outputting Risk %, Tier & care pathway."),
        ("One-Click Report Exports:", "Instant downloads for cleaned CSV, summary CSV & Markdown executive report."),
        ("Decision-Support Note:", "Clearly framed as triage guidance, never standalone medical diagnosis."),
    ], size=11.5, space_after=12)

    # ==================== SLIDE 13: RECOMMENDATIONS ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Actionable Business & Clinical Recommendations",
                      "Evidence-backed interventions directly tied to verified cohort findings", 13, TOTAL)

    cards = [
        ("01", "Transitional Care for High Utilizers", "Target 5,730 encounters with ER>=2 or Inpatient>=1 (40.59% rate; 68.15% at 5 visits). Assign nurse case managers prior to discharge.", CRIMSON),
        ("02", "SNF / Home Health Handoff Bundles", "Age 70+ SNF/Home Health reaches 45.80% (Left AMA 43.23% vs Home 27.54%). Standardize digital handoffs & 48h pharmacist reconciliation.", NAVY),
        ("03", "7-Day Cardio-Diabetic Follow-Up", "Circulatory (34.02%) & Diabetes (33.07%) lead risk; HbA1c >8% hits 37.70%. Mandate 7-day telehealth or clinic glycemic check-ins.", TEAL),
        ("04", "EHR Risk Triage Deployment", "Embed Logistic Regression (Recall 56.88%, AUC 0.6645) inside discharge planning as human-in-the-loop decision support.", BLUE),
    ]
    positions = [(0.55, 1.45), (6.80, 1.45), (0.55, 4.25), (6.80, 4.25)]
    for (num, ctitle, cbody, clr), (cx, cy) in zip(cards, positions):
        add_rect(s, cx, cy, 5.95, 2.40, fill_color=CARD_BG, border_color=BORDER, rounded=True)
        add_rect(s, cx, cy, 0.14, 2.40, fill_color=clr)
        add_text(s, cx + 0.35, cy + 0.25, 0.9, 0.65, num, size=32, color=clr, bold=True)
        add_text(s, cx + 1.25, cy + 0.36, 4.4, 0.45, ctitle, size=15, color=NAVY, bold=True)
        add_text(s, cx + 0.35, cy + 1.05, 5.3, 1.15, cbody, size=12, color=TEXT_DARK)

    # ==================== SLIDE 14: DELIVERABLES & GITHUB ====================
    s = prs.slides.add_slide(blank)
    add_header_footer(s, "Submission Deliverables & Thank You",
                      "All source code, executed notebook, SRS, charts, and presentation versioned on GitHub", 14, TOTAL)

    add_table(s, 0.55, 1.38, 12.23, 3.25,
              ["HCL Tech Requirement", "Delivered Artifact", "Status"],
              [
                  ["Python IPYNB File (Executed)", "notebooks/exploratory_data_analysis.ipynb (with real outputs & charts)", "Completed"],
                  ["Separate SRS File", "docs/SRS_Patient_Readmission_Analysis.docx & .md (IEEE-830)", "Completed"],
                  ["GitHub Link inside SRS", GITHUB_URL, "Completed"],
                  ["PowerPoint Presentation", "docs/Patient_Readmission_Analysis_Presentation.pptx (14 slides)", "Completed"],
                  ["Code Uploaded on GitHub", f"{GITHUB_URL}  (branch: main)", "Completed"],
                  ["Excel Right-Corner Details", "Placeholders reserved in Cover Slide, SRS & Notebook", "Pending Excel"],
              ],
              col_ratios=[3.2, 7.0, 2.0], font_size=11)

    add_rect(s, 0.55, 4.95, 12.23, 1.75, fill_color=NAVY, rounded=True)
    add_rect(s, 0.55, 4.95, 12.23, 0.08, fill_color=TEAL_LIGHT)
    add_text(s, 0.9, 5.18, 11.5, 0.65, "Thank You!  Questions & Review Welcome",
             size=26, color=WHITE, bold=True, align=PP_ALIGN.CENTER)
    add_text(s, 0.9, 5.88, 11.5, 0.45, f"GitHub Repository:  {GITHUB_URL}",
             size=14, color=TEAL_LIGHT, bold=True, align=PP_ALIGN.CENTER)

    os.makedirs("docs", exist_ok=True)
    prs.save(OUTPUT_PATH)
    print(f"Presentation saved successfully: {OUTPUT_PATH} ({len(prs.slides)} slides)")


if __name__ == "__main__":
    build_presentation()
