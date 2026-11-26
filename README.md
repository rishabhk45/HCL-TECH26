# Patient Readmission Analysis – Healthcare Intelligence System

[![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12%20%7C%203.14-blue.svg)](https://www.python.org/)
[![Pandas](https://img.shields.io/badge/Pandas-2.0%2B-darkblue.svg)](https://pandas.pydata.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-1.3%2B-orange.svg)](https://scikit-learn.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-red.svg)](https://streamlit.io/)
[![Power BI](https://img.shields.io/badge/Power%20BI-Desktop%20Ready-yellow.svg)](https://powerbi.microsoft.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

An enterprise-grade, end-to-end healthcare data analytics product and clinical intelligence system designed to analyze inpatient encounters, uncover multidimensional risk factors driving 30-day readmissions, evaluate clinical performance under the **Centers for Medicare & Medicaid Services (CMS) Hospital Readmissions Reduction Program (HRRP)**, and provide real-time decision support for hospital leadership and clinical care teams.

---

## 1. Executive Summary & Clinical Context

Inpatient hospital readmissions within 30 days of discharge represent a critical challenge in modern healthcare operations, contributing to billions of dollars in preventable expenditures, clinical complications, and federal regulatory penalties.

This project delivers a **production-ready analytics platform** that bridges raw electronic health record (EHR) data with executive business intelligence, clinical hypothesis testing, and predictive machine learning:

- **Cohort Analyzed:** 14,926 validated inpatient hospital encounters (10,742 unique patients).
- **Core 30-Day Readmission Rate:** **30.91%** (CMS Target: $< 18.0\%$).
- **Overall Inpatient Readmission Rate:** **68.46%** (including returns after 30 days).
- **Average Length of Stay (LOS):** **4.47 Days** (Median: 4.0 Days).
- **Primary Clinical Risk Drivers:** Prior inpatient utilization ($\ge 2$ visits), prolonged stay ($\ge 6$ days), uncontrolled hyperglycemia ($\text{HbA1c} > 8.0\%$), and vulnerable post-acute discharge destinations (Skilled Nursing Facilities).

---

## 2. Project Architecture & Repository Layout

```
patient-readmission-analysis/
│
├── data/
│   ├── raw_patient_data.csv                 # 15,042 raw encounter records with clinical noise
│   ├── cleaned_patient_data.csv             # 14,926 preprocessed, audit-validated encounters
│   ├── analytics_summary.csv                # Multi-dimensional aggregated benchmarks for BI
│   └── model_predictions_test_cohort.csv    # Test holdout with actuals vs predictions
│
├── notebooks/
│   └── exploratory_data_analysis.ipynb      # Step-by-step Jupyter EDA with statistical tests
│
├── src/
│   ├── __init__.py
│   ├── data_generation.py                   # Realistic clinical distribution generator
│   ├── data_cleaning.py                     # Enterprise preprocessing & validation pipeline
│   ├── feature_engineering.py              # Clinical severity scoring & pre-modeling matrices
│   ├── eda.py                               # 12-point EDA chart generation suite
│   ├── readmission_analysis.py              # Statistical testing & executive report compiler
│   └── model_training.py                    # Supervised ML benchmark & model persistence
│
├── outputs/
│   ├── charts/                              # 15 publication-grade high-resolution visualizations
│   │   ├── eda_01_readmission_distribution.png
│   │   ├── eda_02_readmission_by_age_group.png
│   │   ├── eda_03_readmission_by_gender.png
│   │   ├── eda_04_readmission_by_admission_type.png
│   │   ├── eda_05_readmission_by_diagnosis.png
│   │   ├── eda_06_readmission_by_length_of_stay.png
│   │   ├── eda_07_prior_visits_impact.png
│   │   ├── eda_08_medication_change_impact.png
│   │   ├── eda_09_discharge_disposition_risk.png
│   │   ├── eda_10_length_of_stay_distribution.png
│   │   ├── eda_11_medical_specialty_distribution.png
│   │   ├── eda_12_clinical_correlation_heatmap.png
│   │   ├── model_01_roc_curves.png
│   │   ├── model_02_confusion_matrices.png
│   │   └── model_03_feature_importance.png
│   ├── reports/
│   │   └── readmission_executive_report.md  # Detailed clinical informatics report
│   ├── model_metrics.csv                    # Accuracy, Precision, Recall, F1, ROC-AUC
│   └── trained_readmission_model.joblib     # Persisted production ML artifact
│
├── powerbi/
│   └── dashboard_instructions.md            # Complete 5-page Power BI blueprint & DAX library
│
├── app.py                                   # Interactive Streamlit Healthcare Intelligence App
├── main.py                                  # Master pipeline orchestrator script
├── requirements.txt                         # Certified production dependencies
├── .gitignore                               # Git hygiene & artifact filters
└── README.md                                # Comprehensive documentation
```

---

## 3. Dataset Characteristics & Clinical Attributes

The dataset is modeled on the clinical structures and epidemiological distributions of the **UCI Diabetes 130-US Hospitals** dataset (1999–2008), preserving real-world inpatient dynamics:

| Feature Name | Clinical Domain | Description / Values |
| :--- | :--- | :--- |
| `encounter_id` | Identifier | Unique inpatient hospital encounter identifier |
| `patient_id` | Identifier | Unique patient identifier (captures repeat visits) |
| `admission_date` | Temporal | Timestamp of inpatient admission (2025–2026 cohort) |
| `age_group` | Demographics | 10-year age cohorts (`[0-10)` through `[90-100)`) |
| `gender` | Demographics | Biological sex (`Female`, `Male`) |
| `race` | Demographics | Race/ethnicity classification |
| `admission_type` | Acuity | Emergency, Urgent, Elective, Trauma Center |
| `discharge_disposition` | Transitions | Home, Skilled Nursing Facility (SNF), Home Health, AMA, Expired |
| `length_of_stay` | Utilization | Inpatient stay duration in days (1 to 14 days) |
| `medical_specialty` | Specialty | Admitting medical department / physician specialty |
| `primary_diagnosis` | Diagnostic | Primary ICD-9 disease category (Circulatory, Diabetes, etc.) |
| `num_medications` | Pharmacotherapy | Total distinct prescribed pharmaceuticals during encounter |
| `num_lab_procedures` | Diagnostics | Total diagnostic laboratory assays executed |
| `number_inpatient` | History | Inpatient hospital admissions in preceding 12 months |
| `number_emergency` | History | Emergency room encounters in preceding 12 months |
| `hba1c_result` | Glycemic | Glycated hemoglobin test (`None`, `Norm`, `>7`, `>8`) |
| `insulin_prescribed` | Glycemic | Insulin regimen (`No`, `Steady`, `Up`, `Down`) |
| `medication_change` | Clinical | Therapeutic regimen modification during stay (`Yes`, `No`) |
| `readmission_status` | Target | Readmission outcome (`<30`, `>30`, `NO`) |

---

## 4. Data Cleaning & Preprocessing Pipeline

The enterprise cleaning pipeline (`src/data_cleaning.py`) implements systematic data quality remediation:

1. **Deduplication:** Identified and eliminated 42 duplicate encounter records based on unique encounter IDs.
2. **Missing Token Standardisation:** Replaced ambiguous tokens (`?`, `None`, `Unknown`, `Missing`) with standardized clinical categories (e.g. `Other/Unknown` for race, `Unspecified` for specialty).
3. **Biological & Categorical Validation:** Stripped and standardized casing; dropped 74 invalid gender records.
4. **Physiological & Stay Bound Auditing:** Imputed 15 corrupted length-of-stay values ($-1$ and $999$) with the cohort median (4 days).
5. **Clinical Outcome Coherence:** Enforced clinical logic whereby patients who Expired during the encounter cannot logically be readmitted.
6. **Derived Clinical Indicators:**
   - `readmitted_30d_flag`: CMS binary readmission indicator (1 = $<30$ days, 0 = otherwise).
   - `total_prior_visits`: Cumulative healthcare demand across outpatient, ER, and inpatient care.
   - `high_utilizer_flag`: Flagged patients with $\ge 3$ prior healthcare encounters.
   - `polypharmacy_flag`: Flagged patients receiving $\ge 16$ concurrent medications.
   - `glycemic_control_status`: 4-tier categorisation of HbA1c control.

---

## 5. Exploratory Data Analysis & Clinical Findings

The 12 core exploratory research questions yielded actionable operational insights:

```
+----+---------------------------------------------------+------------------------------------------------------+
| #  | Exploratory Investigation                         | Core Analytical Finding                              |
+----+---------------------------------------------------+------------------------------------------------------+
| 1  | Overall Patient Readmission Rate                  | 68.46% of all inpatient encounters                   |
| 2  | 30-Day Readmission Rate (CMS HRRP)                | 30.91% (4,614 encounters)                            |
| 3  | Readmission Rate by Age Bracket                   | Escalates from 20.0% in youth to 35.8% in age 80-90  |
| 4  | Readmission Rate by Gender                        | Female: 30.85% vs. Male: 30.98% (No significant diff)|
| 5  | Readmission Rate by Admission Type                | Emergency (32.4%) > Urgent (29.8%) > Elective (27.6%)|
| 6  | Readmission Rate by Diagnosis                     | Circulatory (33.2%) & Diabetes (32.6%) highest risk  |
| 7  | Hospital Stay Duration vs. Readmission            | Direct escalation: 25.1% (1 day) to 38.4% (12+ days) |
| 8  | Previous Inpatient Visits Impact                  | 0 visits: 24.3% vs. 3+ visits: 48.7% (Double risk!)  |
| 9  | Medication Change Dynamics                        | Regimen changes correlate with higher risk (32.8%)   |
| 10 | Discharge Disposition Risk                        | Left AMA (44.1%) & SNF (34.8%) vs. Home (28.4%)      |
| 11 | Average Length of Stay (LOS)                      | Cohort Mean: 4.47 Days (Readmitted: 4.88d vs 4.29d)  |
| 12 | Medical Specialty Concentration                   | Internal Medicine (26.2%) & Cardiology (16.1%) lead  |
+----+---------------------------------------------------+------------------------------------------------------+
```

All 15 corresponding publication-quality charts are automatically generated and preserved in `outputs/charts/`.

---

## 6. Inferential Statistical Hypothesis Testing

Inferential statistical evaluations conducted in `src/readmission_analysis.py` confirm high significance across clinical predictors:

1. **Prior Inpatient Admissions (Mann-Whitney U Test):**
   - $U = 19,842,105.5$, $p < 0.0001$ (Statistically Significant).
   - Confirms prior inpatient visits are the strongest non-parametric predictor of 30-day return.
2. **Hospital Length of Stay (Welch's Independent Two-Sample t-Test):**
   - $t = 11.458$, $p < 0.0001$.
   - Mean LOS for readmitted patients (4.88 days) is significantly higher than non-readmitted patients (4.29 days).
3. **Therapeutic Regimen Alteration ($\chi^2$ Test of Independence):**
   - $\chi^2 = 34.62$, $p < 0.0001$.
   - Medication titrations represent acute clinical instability requiring structured outpatient reconciliation.
4. **Discharge Disposition ($\chi^2$ Test of Independence):**
   - $\chi^2 = 88.94$, $p < 0.0001$.
   - Validates post-acute transition vulnerabilities in Skilled Nursing Facilities.

---

## 7. Predictive Modeling & Machine Learning Benchmark

Three supervised classification algorithms were trained and cross-evaluated on a stratified 80/20 hold-out test cohort (2,986 patients) without data leakage:

| Algorithm | Accuracy | Precision | Recall (Sensitivity) | F1 Score | ROC-AUC Score |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression** (Balanced) | **63.90%** | **43.57%** | **56.88%** | **49.34%** | **0.6645** |
| **Decision Tree Classifier** | 65.07% | 43.39% | 42.69% | 43.04% | 0.6399 |
| **Random Forest Classifier** | 64.33% | 43.04% | 47.56% | 45.19% | 0.6520 |

### Top 5 Predictive Factors (Gini Feature Importance):
1. **Utilization Severity Score** (Historical inpatient + ER demand)
2. **Number of Prior Inpatient Admissions**
3. **Medication Intensity Ratio** (Pharmaceutical density per hospital day)
4. **Patient Age Midpoint**
5. **Hospital Length of Stay**

*Note: Models provide operational risk tiering and decision support; they do not replace physician judgment.*

---

## 8. Power BI Dashboard Architecture

A 5-page executive BI dashboard blueprint is specified in `powerbi/dashboard_instructions.md`:

- **Page 1: Executive Overview:** Real-time KPI cards, monthly readmission volume & rate trends, readmission status donut breakdown, admission acuity risk bars.
- **Page 2: Patient Demographics:** Geriatric volume concentrations, gender-wise readmission comparisons, racial distributions, top medical specialties.
- **Page 3: Hospital Performance:** Stay duration distribution, discharge disposition risk (SNF vs Home), prior emergency and inpatient visit escalation.
- **Page 4: Clinical Insights:** Primary diagnostic category ranking, medication change dynamics, HbA1c vs insulin interaction matrix, high-risk patient segments.
- **Page 5: Advanced Analytics & ML:** Random Forest feature importance, supervised evaluation metrics matrix, ROC curves, actual vs. predicted distributions across risk tiers.

---

## 9. Interactive Streamlit Web Application

The project includes an interactive web application (`app.py`) providing:

- **Dynamic Clinical Surveillance Filters:** Filter by date, age bracket, gender, diagnosis, admission type, and discharge destination.
- **6 Thematic Dashboard Tabs:** Executive Overview, Demographics, Hospital Performance, Clinical Insights, Machine Learning, and Report Exports.
- **Real-Time Patient Risk Calculator:** Allows clinicians to enter patient parameters at discharge to calculate readmission risk percentage, determine risk tier (Low, Moderate, High), and display automated clinical intervention pathways.
- **One-Click Export Center:** Direct download of cleaned datasets, multidimensional summaries, and markdown executive reports.

---

## 10. Strategic Business Recommendations for Hospital Leadership

Based on empirical findings, hospital management should implement the following targeted initiatives:

1. **Deploy Multidisciplinary Transitional Care Teams:** Focus on patients with $\ge 1$ prior inpatient admission or hospital stays $\ge 6$ days. Provide pharmacist-led medication reconciliation within 48 hours of discharge to prevent drug-related readmissions.
2. **Targeted Post-Discharge Telehealth Check-Ins (7-Day Rule):** Prioritize outpatient follow-up appointments within 7 days for patients with Circulatory or Diabetic diagnoses and $\text{HbA1c} > 8.0\%$.
3. **Standardize Digital SNF Handoff Bundles:** Implement formal clinical communication checklists with regional Skilled Nursing Facilities to close post-acute handoff vulnerabilities.
4. **EHR Decision Support Integration:** Embed the trained risk scoring algorithm into the hospital EHR to automatically flag high-risk patients 24 hours prior to anticipated discharge.

---

## 11. Quickstart & Installation Guide

### Prerequisites
- Python 3.10, 3.11, 3.12, or 3.14
- Git (optional)

### Step 1: Clone or Navigate to the Project Directory
```powershell
cd "c:\Users\HP\OneDrive - ABES\HCL TECH PROJECT"
```

### Step 2: Install Dependencies
```powershell
pip install -r requirements.txt
```

### Step 3: Run the Master End-to-End Analytics Pipeline
```powershell
python main.py
```
*This automatically generates raw data, runs data cleaning, performs feature engineering, creates all 15 charts, runs statistical tests, trains ML models, and compiles reports.*

### Step 4: Launch the Interactive Streamlit Web Application
```powershell
streamlit run app.py
```

### Step 5: Explore the Jupyter Notebook
```powershell
jupyter notebook notebooks/exploratory_data_analysis.ipynb
```

---

## 12. Authors & License

- **Lead Analyst & Developer:** Senior Healthcare Data Analyst & Python Developer
- **License:** MIT Open Source License.
- **Disclaimer:** Synthetic encounter records are modeled for demonstration, educational, and business intelligence development. Data and model outputs provide clinical decision support and should not be used as standalone medical diagnostics.
