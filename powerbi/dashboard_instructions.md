# Power BI Implementation Blueprint – Healthcare Intelligence Dashboard

## Patient Readmission Analysis & Clinical Decision-Support System

---

## 1. Executive Summary & Design System

This blueprint provides the end-to-end specifications for constructing the **"Patient Readmission Analysis – Healthcare Intelligence System"** in **Power BI Desktop**.

### Clinical Color Palette & Theme Tokens
- **Primary Navy (Executive Header & Cards):** `#1A365D`
- **Clinical Teal (Benchmark & Highlights):** `#008080` / `#0D9488`
- **Soft Healthcare Blue (Volume Bars):** `#3182CE`
- **High-Risk Crimson (Alerts & 30-Day Readmission):** `#E53E3E`
- **Moderate Warning Amber (30+ Days Readmission):** `#DD6B20`
- **Neutral Light Slate (Canvas Background):** `#F7FAFC`
- **Card Background:** `#FFFFFF` with soft border `#E2E8F0`

### Canvas Settings
- **Page Size:** 16:9 Standard (1920 x 1080 px or 1280 x 720 px)
- **Grid Alignment:** Snap to grid enabled (8px grid spacing)

---

## 2. Data Model Architecture (Star Schema)

The dashboard is powered by three curated, export-ready CSV tables located in `data/`:

```
┌─────────────────────────────────┐
│     dim_date / Calendar         │
└────────────────┬────────────────┘
                 │ 1
                 │
                 │ * (admission_date)
┌────────────────┴────────────────┐         1 ┌─────────────────────────────┐
│  fact_encounters                ├───────────┤ dim_patient_demographics    │
│  (cleaned_patient_data.csv)     │           │ (Unique Patient Profiles)   │
└────────────────┬────────────────┘           └─────────────────────────────┘
                 │ * (encounter_id)
                 │
                 │ 1
┌────────────────┴────────────────────────┐
│  fact_model_predictions                 │
│  (model_predictions_test_cohort.csv)    │
└─────────────────────────────────────────┘
```

### Table 1: `fact_encounters` (`data/cleaned_patient_data.csv`)
- **Key Granularity:** 1 row per inpatient hospital encounter (`encounter_id`).
- **Core Fields:** `patient_id`, `admission_date`, `race`, `gender`, `age_group`, `admission_type`, `discharge_disposition`, `length_of_stay`, `medical_specialty`, `num_lab_procedures`, `num_procedures`, `num_medications`, `number_inpatient`, `number_emergency`, `number_outpatient`, `primary_diagnosis`, `hba1c_result`, `insulin_prescribed`, `medication_change`, `readmission_status`, `readmitted_30d_flag`, `readmitted_overall_flag`, `readmission_category`.

### Table 2: `analytics_summary` (`data/analytics_summary.csv`)
- Pre-aggregated benchmark rates across clinical dimensions for executive summary matrix.

### Table 3: `model_predictions` (`data/model_predictions_test_cohort.csv`)
- Supervised ML validation cohort containing `actual_readmitted_30d`, `predicted_readmitted_30d`, `predicted_risk_probability`, and `risk_tier`.

---

## 3. Complete DAX Measures Library

Create a dedicated calculation table in Power BI named `_Measures`:

### Core Volume & Demographics
```dax
Total Encounters = 
COUNTROWS(fact_encounters)

Total Unique Patients = 
DISTINCTCOUNT(fact_encounters[patient_id])

Encounters per Patient Ratio = 
DIVIDE([Total Encounters], [Total Unique Patients], 0)
```

### Readmission Metrics (CMS HRRP Standard)
```dax
Total 30Day Readmissions = 
SUM(fact_encounters[readmitted_30d_flag])

Total Overall Readmissions = 
SUM(fact_encounters[readmitted_overall_flag])

30Day Readmission Rate = 
DIVIDE(
    [Total 30Day Readmissions],
    [Total Encounters],
    0
)

Overall Readmission Rate = 
DIVIDE(
    [Total Overall Readmissions],
    [Total Encounters],
    0
)

Readmissions 30Plus Days = 
CALCULATE(
    COUNTROWS(fact_encounters),
    fact_encounters[readmission_status] = ">30"
)

Non Readmitted Count = 
CALCULATE(
    COUNTROWS(fact_encounters),
    fact_encounters[readmission_status] = "NO"
)
```

### Hospital Utilization & Inpatient Acuity
```dax
Average Length of Stay = 
AVERAGE(fact_encounters[length_of_stay])

Median Length of Stay = 
MEDIAN(fact_encounters[length_of_stay])

Average Medications = 
AVERAGE(fact_encounters[num_medications])

Average Lab Procedures = 
AVERAGE(fact_encounters[num_lab_procedures])

High Utilizer Encounters = 
CALCULATE(
    COUNTROWS(fact_encounters),
    fact_encounters[high_utilizer_flag] = 1
)

High Utilizer Percentage = 
DIVIDE([High Utilizer Encounters], [Total Encounters], 0)
```

### Predictive Model Evaluation Measures
```dax
Model Accuracy = 
DIVIDE(
    CALCULATE(COUNTROWS(model_predictions), model_predictions[actual_readmitted_30d] = model_predictions[predicted_readmitted_30d]),
    COUNTROWS(model_predictions),
    0
)

High Risk Cohort Volume = 
CALCULATE(
    COUNTROWS(model_predictions),
    model_predictions[risk_tier] = "High Risk (>60%)"
)
```

### Dynamic Card Subtitles & KPI Targets
```dax
30Day Rate Target Diff = 
VAR TargetRate = 0.180 -- CMS HRRP Benchmark of 18.0%
VAR Diff = [30Day Readmission Rate] - TargetRate
RETURN
IF(Diff > 0, 
    "+" & FORMAT(Diff * 100, "0.0") & "% above CMS benchmark", 
    FORMAT(Diff * 100, "0.0") & "% below CMS benchmark"
)
```

---

## 4. Multi-Page Dashboard Architecture & Wireframe Specifications

### Global Slicer Pane (Consistent across Pages 1–4)
Place a top or left-side collapsible filtering ribbon containing:
1. **Age Bracket:** Dropdown list (`fact_encounters[age_group]`)
2. **Gender:** Horizontal pill buttons (`fact_encounters[gender]`)
3. **Primary Diagnosis:** Multi-select dropdown (`fact_encounters[primary_diagnosis]`)
4. **Admission Acuity:** Dropdown (`fact_encounters[admission_type]`)
5. **Medical Specialty:** Searchable dropdown (`fact_encounters[medical_specialty]`)
6. **Discharge Disposition:** Searchable dropdown (`fact_encounters[discharge_disposition]`)

---

### Page 1: Executive Overview

#### 1. Header & Title Block (Top banner, height: 75px)
- **Title:** "Patient Readmission Analysis – Healthcare Intelligence System"
- **Subtitle:** "Executive Operational & Clinical Quality Surveillance (CMS HRRP Monitoring)"
- **Refresh/Cohort Badge:** "14,926 Encounters | 2025–2026 Cohort"

#### 2. KPI Cards Row (Y: 90px to 190px, 6 equal-width cards)
1. **Total Patients:** `[Total Unique Patients]` (Formatted: `10,742`)
2. **Total Encounters:** `[Total Encounters]` (Formatted: `14,926`)
3. **30-Day Readmission Rate:** `[30Day Readmission Rate]` (Formatted: `30.91%`, conditional color: Crimson)
4. **Overall Readmission Rate:** `[Overall Readmission Rate]` (Formatted: `68.46%`)
5. **Average Length of Stay:** `[Average Length of Stay]` (Formatted: `4.47 Days`)
6. **Total 30-Day Readmissions:** `[Total 30Day Readmissions]` (Formatted: `4,614`)

#### 3. Visualizations Grid (Y: 210px to 1040px)
- **Visual 1 (Top Left, Area / Line Chart):**
  - *Title:* "Monthly Readmission Volume Trends (2025–2026)"
  - *X-Axis:* `fact_encounters[admission_year_month]`
  - *Y-Axis:* `[Total 30Day Readmissions]` and `[30Day Readmission Rate]` (Secondary Axis).
  - *Formatting:* Teal area fill with Crimson line for rate.
- **Visual 2 (Top Right, Donut Chart):**
  - *Title:* "Patient Readmission Status Breakdown"
  - *Legend:* `fact_encounters[readmission_category]`
  - *Values:* `[Total Encounters]`
  - *Colors:* Readmitted <30 Days (`#E53E3E`), Readmitted >30 Days (`#DD6B20`), No Readmission (`#3182CE`).
- **Visual 3 (Bottom Left, Clustered Bar Chart):**
  - *Title:* "Inpatient Volume and 30-Day Readmission Rate by Age Group"
  - *Y-Axis:* `fact_encounters[age_group]`
  - *X-Axis (Bar):* `[Total Encounters]`
  - *Line Overlay:* `[30Day Readmission Rate]`
- **Visual 4 (Bottom Right, Horizontal Bar Chart):**
  - *Title:* "30-Day Readmission Rate by Admission Acuity Type"
  - *Y-Axis:* `fact_encounters[admission_type]`
  - *X-Axis:* `[30Day Readmission Rate]`
  - *Data Labels:* Enabled (`0.0%`).

---

### Page 2: Patient Demographics

- **Visual 1 (Column Chart):** "Patient Age Distribution & Geriatric Concentration" (`age_group` vs `Total Encounters`).
- **Visual 2 (100% Stacked Bar):** "Gender-wise Readmission Breakdown" (`gender` on Y-axis, `readmission_category` in legend).
- **Visual 3 (Treemap):** "Encounter Distribution by Patient Race" (`race` categories, size = `[Total Encounters]`, tooltip = `[30Day Readmission Rate]`).
- **Visual 4 (Scatter Plot / Bubble):** "Age Midpoint vs. Length of Stay by Readmission Status"
  - *X-Axis:* `age_midpoint`
  - *Y-Axis:* `Average Length of Stay`
  - *Bubble Size:* `Total Encounters`
  - *Legend:* `readmission_category`.
- **Visual 5 (Horizontal Bar):** "Top 10 Medical Specialties by Patient Volume" (`medical_specialty` vs `Total Encounters`).

---

### Page 3: Hospital Performance & Operational Drivers

- **Visual 1 (Histogram / Column):** "Length of Stay Distribution vs 30-Day Readmission Risk"
  - *X-Axis:* `length_of_stay` (1 to 14 days)
  - *Y-Axis:* `[Total Encounters]`
  - *Line Axis:* `[30Day Readmission Rate]`.
- **Visual 2 (Bar Chart):** "Readmission Rate by Discharge Disposition"
  - *Y-Axis:* `discharge_disposition` (Home, SNF, Home Health, AMA, etc.)
  - *X-Axis:* `[30Day Readmission Rate]` (Highlights SNF and Home Health as high risk).
- **Visual 3 (Clustered Column):** "Prior Emergency Room Encounters vs. 30-Day Readmission Rate"
  - *X-Axis:* `number_emergency` (0, 1, 2, 3, 4+)
  - *Y-Axis:* `[30Day Readmission Rate]` (Demonstrates direct escalation from 28% to >45%).
- **Visual 4 (Clustered Column):** "Prior Inpatient Admissions vs. 30-Day Readmission Rate"
  - *X-Axis:* `number_inpatient` (0, 1, 2, 3, 4+)
  - *Y-Axis:* `[30Day Readmission Rate]`.

---

### Page 4: Clinical Insights & Glycemic Management

- **Visual 1 (Horizontal Bar):** "30-Day Readmission Rate by Primary Diagnostic Category"
  - *Categories:* Circulatory, Diabetes, Respiratory, Digestive, Genitourinary, Musculoskeletal, Injury, Neoplasms.
  - *Conditional Formatting:* Fill bars with Red if rate $\ge 32\%$.
- **Visual 2 (Column Chart):** "Therapeutic Regimen Change vs. Readmission Rate"
  - *X-Axis:* `medication_change` (Yes vs No)
  - *Y-Axis:* `[30Day Readmission Rate]`.
- **Visual 3 (Matrix Grid):** "HbA1c Test Result vs. Insulin Titration Risk Matrix"
  - *Rows:* `hba1c_result` (Norm, >7, >8, None)
  - *Columns:* `insulin_prescribed` (No, Steady, Up, Down)
  - *Values:* `[30Day Readmission Rate]` (Heatmap color scale).
- **Visual 4 (Card Group / Callout):** "High-Risk Segment Surveillance"
  - *Card A:* Cardio-Diabetic Encounters (`3,842`)
  - *Card B:* Uncontrolled A1C without Med Titration (`789`)
  - *Card C:* Polypharmacy Encounters $\ge 16$ Meds (`7,215`).

---

### Page 5: Advanced Analytics & Machine Learning Decision Support

- **Visual 1 (Horizontal Bar Chart):** "Model Feature Importance (Random Forest Classifier)"
  - *Data Source:* Top 15 features from `model_03_feature_importance.png` / `outputs/model_metrics.csv`.
  - *Top Features:* `utilization_severity_score`, `number_inpatient`, `medication_intensity_ratio`, `age_midpoint`, `length_of_stay`.
- **Visual 2 (Table / Matrix):** "Supervised Model Evaluation Benchmark"
  - *Columns:* Model Name, Accuracy, Precision, Recall, F1 Score, ROC-AUC
  - *Rows:* Logistic Regression, Decision Tree, Random Forest.
- **Visual 3 (Image Embed or Donut):** "Actual vs. Predicted 30-Day Readmissions (Test Cohort)"
  - *Data Source:* `data/model_predictions_test_cohort.csv`
  - *Fields:* `actual_readmitted_30d` vs `predicted_readmitted_30d`.
- **Visual 4 (Stacked Column):** "Patient Count by Predicted Risk Tier"
  - *X-Axis:* `risk_tier` (Low Risk <30%, Moderate Risk 30-60%, High Risk >60%)
  - *Legend:* `actual_readmitted_30d` (Validates model calibration).

---

## 5. Step-by-Step Power BI Desktop Build Instructions

1. **Step 1: Open Power BI Desktop & Load CSV Files**
   - Click `Get Data` -> `Text/CSV`.
   - Select `data/cleaned_patient_data.csv`. Name table `fact_encounters`.
   - Select `data/analytics_summary.csv`. Name table `analytics_summary`.
   - Select `data/model_predictions_test_cohort.csv`. Name table `model_predictions`.
2. **Step 2: Power Query Data Types Check**
   - Verify `admission_date` is detected as `Date`.
   - Verify `length_of_stay`, `num_medications`, `readmitted_30d_flag` are `Whole Number`.
   - Click `Close & Apply`.
3. **Step 3: Create Measures Table**
   - In Report View, click `Enter Data`, name table `_Measures`.
   - Paste the DAX formulas provided in Section 3 above.
4. **Step 4: Build Canvas Pages 1 through 5**
   - Follow the layout coordinate grid and visual type specifications from Section 4.
   - Insert Slicers on the top banner.
   - Configure drill-through from Executive Overview to Clinical Insights.
5. **Step 5: Publish & Export**
   - Save file as `Patient_Readmission_Healthcare_Intelligence.pbix`.
   - Export to PDF or publish to Power BI Service for clinical stakeholder distribution.
