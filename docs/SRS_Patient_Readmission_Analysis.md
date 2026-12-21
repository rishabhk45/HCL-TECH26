# Software Requirements Specification (SRS)
## Patient Readmission Analysis – Healthcare Intelligence System

**Document Version:** 1.0 (IEEE 830-1998 Structured Specification)  
**Date:** 21 December 2026  
**GitHub Repository:** [https://github.com/rishabhk45/HCL-TECH26](https://github.com/rishabhk45/HCL-TECH26)  
**Clone URL:** `https://github.com/rishabhk45/HCL-TECH26.git`  

---

### Submission & Team Details (From HCL Tech Excel Sheet – Right Corner)

> **Action Required:** The reference Excel file was not available in the project workspace. Replace the bracketed fields below with the exact details listed in the right corner of your Excel file.

| Field | Value |
| :--- | :--- |
| **Project Title** | Patient Readmission Analysis – Healthcare Intelligence System |
| **Organization / Track** | HCL Tech Project Submission |
| **GitHub Repository Link** | https://github.com/rishabhk45/HCL-TECH26 |
| **Team / Student Name(s)** | `[Add from Excel right corner]` |
| **Roll Number / Student ID(s)** | `[Add from Excel right corner]` |
| **Institution / Department / Batch** | `[Add from Excel right corner]` |
| **Faculty / Industry Mentor** | `[Add from Excel right corner]` |
| **Submission ID / Group No.** | `[Add from Excel right corner]` |
| **Other Excel Right-Corner Metadata** | `[Add any remaining notes from Excel right corner]` |

---

### Revision History

| Version | Date | Description | Author |
| :---: | :---: | :--- | :--- |
| 1.0 | 21 December 2026 | Initial complete IEEE-830 SRS incorporating verified pipeline metrics, ML benchmarks, Power BI blueprint, Streamlit dashboard, and GitHub link | Project Team |

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) defines the functional, non-functional, data, analytical, predictive modeling, and interface requirements for the **Patient Readmission Analysis – Healthcare Intelligence System**. The document serves as the formal technical contract and submission reference for HCL Tech evaluators, faculty reviewers, hospital analytics stakeholders, and developers.

### 1.2 Scope
The system is an end-to-end healthcare data analytics and business intelligence product that:
- Ingests structured hospital inpatient encounter records (CSV format) and executes automated, auditable preprocessing.
- Performs 12-point Exploratory Data Analysis (EDA) with publication-grade visualizations (Matplotlib, Seaborn, and interactive Plotly).
- Executes formal inferential statistical hypothesis testing (Mann-Whitney U, Welch's t-test, Pearson's Chi-Square).
- Trains and benchmarks three supervised Machine Learning classifiers (**Logistic Regression**, **Decision Tree**, **Random Forest**) without target or temporal leakage to stratify 30-day readmission risk.
- Delivers interactive decision-support dashboards via a **Streamlit Web Application** (`app.py`) and a **5-page Power BI Desktop Blueprint** (`powerbi/dashboard_instructions.md`).
- Produces downloadable CSV summaries, executive Markdown insights reports, an executed Jupyter Notebook (`notebooks/exploratory_data_analysis.ipynb`), and reproducible source code hosted on GitHub.

### 1.3 Definitions, Acronyms & Abbreviations

| Term | Definition |
| :--- | :--- |
| **CMS** | Centers for Medicare & Medicaid Services |
| **HRRP** | Hospital Readmissions Reduction Program (tracks 30-day unplanned readmissions) |
| **LOS** | Length of Stay (duration of inpatient hospitalization in days) |
| **HbA1c** | Glycated Hemoglobin (long-term blood glucose control marker) |
| **SNF** | Skilled Nursing Facility |
| **AMA** | Against Medical Advice (patient discharge disposition) |
| **EDA** | Exploratory Data Analysis |
| **ROC-AUC** | Area Under the Receiver Operating Characteristic Curve |
| **DAX** | Data Analysis Expressions (Power BI formula language) |
| **IQR** | Interquartile Range (statistical outlier detection rule) |

### 1.4 References
1. **Project GitHub Repository:** [https://github.com/rishabhk45/HCL-TECH26](https://github.com/rishabhk45/HCL-TECH26)
2. **UCI Machine Learning Repository:** Diabetes 130-US Hospitals for Years 1999–2008 (schema inspiration)
3. **CMS HRRP Policy Framework:** 30-day hospital readmission quality benchmarking standards
4. **IEEE Std 830-1998:** Recommended Practice for Software Requirements Specifications

---

## 2. Overall Description

### 2.1 Product Perspective
The system is a standalone, modular Python-based analytics platform designed to run locally on Windows environments without requiring paid cloud infrastructure or external proprietary databases. All datasets interchange cleanly via CSV files, ensuring direct interoperability with Excel, Jupyter, Streamlit, and Power BI Desktop.

### 2.2 Product Functions (High-Level)
1. **Synthetic Data Generation (`src/data_generation.py`):** Reproducible creation of 15,042 realistic encounter records with calibrated clinical associations and controlled data-quality anomalies.
2. **Data Cleaning & Validation (`src/data_cleaning.py`):** Deduplication, schema standardization, invalid value remediation, clinical coherence enforcement, IQR outlier audit, and derived indicator generation.
3. **Feature Engineering (`src/feature_engineering.py`):** Composite utilization/severity scores and leakage-free one-hot encoding with stratified train/test splitting.
4. **Exploratory Visualization Suite (`src/eda.py`):** Automated generation of 12 high-resolution EDA charts.
5. **Statistical & Executive Reporting (`src/readmission_analysis.py`):** Hypothesis testing, multidimensional summary CSV, and executive Markdown report.
6. **Predictive Modeling (`src/model_training.py`):** Training, evaluation, chart export, model persistence (`.joblib`), and Power BI prediction export.
7. **Interactive Analytics Interfaces:** Streamlit web dashboard (`app.py`), executed Jupyter Notebook (`notebooks/exploratory_data_analysis.ipynb`), and 5-page Power BI Desktop implementation guide (`powerbi/dashboard_instructions.md`).

### 2.3 User Classes & Characteristics
- **Hospital Executives & Quality Officers:** Monitor institutional KPIs (30-day rate, LOS, monthly trends) and CMS HRRP target gaps.
- **Clinical Care / Transitional Care Teams:** Review high-risk segments (frequent utilizers, SNF transfers, cardio-diabetic cohorts) and use the discharge risk calculator as decision support.
- **Data Analysts & BI Developers:** Run reproducible pipelines, audit data cleaning logs, extend EDA notebooks, and maintain Power BI dashboards.
- **Academic / HCL Tech Evaluators:** Review SRS compliance, code quality, GitHub versioning, model validation rigor, and presentation deliverables.

### 2.4 Operating Environment
- **OS:** Windows 10/11 (PowerShell 5.1+ compatible)
- **Runtime:** Python 3.10–3.14 (`py` launcher verified on Python 3.14.1)
- **Core Libraries:** `pandas`, `numpy`, `scipy`, `matplotlib`, `seaborn`, `plotly`, `scikit-learn`, `joblib`, `streamlit`, `jupyter`, `nbconvert`, `python-docx`, `python-pptx`, `openpyxl`
- **BI Tool:** Microsoft Power BI Desktop (CSV ingestion, Star Schema, DAX)
- **Version Control:** Git + GitHub ([https://github.com/rishabhk45/HCL-TECH26](https://github.com/rishabhk45/HCL-TECH26))

### 2.5 Design Constraints & Ethics Disclaimer
- **Synthetic Data Transparency:** The dataset is synthetically generated modeled after the UCI Diabetes 130-US Hospitals structure. It **must never** be presented as real hospital patient data.
- **No Medical Diagnosis Claim:** Predictive risk scores are strictly operational decision-support aids for discharge planning—not standalone clinical diagnoses or treatment prescriptions.
- **No Data Leakage:** Identifiers (`encounter_id`, `patient_id`), dates, and post-discharge target columns are excluded from ML feature matrices.

---

## 3. System Architecture & Pipeline Workflow

```text
[src/data_generation.py]
        │  15,042 raw records (CSV)
        ▼
[src/data_cleaning.py]  ──► data/cleaned_patient_data.csv (14,926 × 38)
        │
        ├──► [src/eda.py]                 ──► outputs/charts/eda_01..12.png
        ├──► [src/readmission_analysis.py]──► data/analytics_summary.csv
        │                                 └──► outputs/reports/readmission_executive_report.md
        ├──► [src/feature_engineering.py] ──► 54 leakage-free predictors (80/20 split)
        │         └──► [src/model_training.py]
        │                   ├──► outputs/model_metrics.csv
        │                   ├──► outputs/trained_readmission_model.joblib
        │                   ├──► outputs/charts/model_01..03.png
        │                   └──► data/model_predictions_test_cohort.csv
        │
        ├──► [notebooks/exploratory_data_analysis.ipynb] (Executed IPYNB)
        ├──► [app.py] (Interactive Streamlit Dashboard @ localhost:8501)
        └──► [powerbi/dashboard_instructions.md] (5-Page Power BI Blueprint)
```

**Orchestrator:** `python main.py` (or `py main.py` on Windows) runs Stages 1–6 end-to-end in ~18–25 seconds.

---

## 4. Functional Requirements

| ID | Requirement Name | Priority | Description & Acceptance Criteria |
| :--- | :--- | :---: | :--- |
| **FR-01** | Data Acquisition / Generation | High | Generate >=10,000 realistic encounters (`15,042` generated) with seed `42` and controlled anomalies (duplicates, `?`, invalid genders, invalid LOS). |
| **FR-02** | Deduplication | High | Detect and remove duplicate `encounter_id` records (`42` removed; `15,000` unique encounters retained before invalid-gender filtering). |
| **FR-03** | Schema & Categorical Standardization | High | Map raw fields to industry `snake_case`, standardize casing, map `?`/`Missing` to explicit labels, and drop invalid gender tokens (`74` dropped). |
| **FR-04** | Invalid Value & Clinical Coherence Handling | High | Impute corrupted LOS values (`-1`, `999`; `15` records) with median (`4` days) and enforce that `Expired` patients cannot be readmitted (`0.00%`). |
| **FR-05** | Outlier Auditing | Medium | Audit numeric columns (`length_of_stay`, `num_lab_procedures`, `num_medications`, `total_prior_visits`) using Tukey's IQR method without dropping valid acute stays. |
| **FR-06** | Calculated Clinical Columns | High | Create `readmitted_30d_flag`, `readmitted_overall_flag`, `readmission_category`, `total_prior_visits`, `high_utilizer_flag`, `polypharmacy_flag`, `los_category`, `age_midpoint`, `glycemic_control_status`, `admission_year_month`. |
| **FR-07** | 12-Point Exploratory Analysis | High | Compute and visualize overall rate, 30-day rate, age, gender, admission type, diagnosis, LOS, prior visits, medication changes, discharge disposition, avg LOS, and specialty distribution. |
| **FR-08** | Correlation & Hypothesis Testing | High | Compute Pearson correlation matrix and execute Mann-Whitney U, Welch's t-test, and Chi-Square tests at alpha = 0.05. |
| **FR-09** | Multidimensional BI Summary Export | High | Export `data/analytics_summary.csv` across 10 clinical dimensions (62 summary rows). |
| **FR-10** | Feature Engineering (Leakage-Free) | High | Engineer `utilization_severity_score`, `medication_intensity_ratio`, `lab_intensity_ratio`, `clinical_vulnerability_score`, `is_cardiopulmonary_or_diabetes`, `uncontrolled_a1c_no_med_change`; produce 54 predictors. |
| **FR-11** | Predictive Model Benchmarking | High | Train Logistic Regression, Decision Tree, and Random Forest (`class_weight='balanced'`) on stratified 80/20 split; evaluate Accuracy, Precision, Recall, F1, ROC-AUC, and Confusion Matrix. |
| **FR-12** | Model Persistence & BI Predictions Export | Medium | Persist Random Forest payload (`.joblib`) and export holdout predictions (`data/model_predictions_test_cohort.csv`) with Low/Moderate/High risk tiers. |
| **FR-13** | Interactive Streamlit Dashboard | High | Provide 6-tab web UI with dynamic sidebar filters (Date, Age, Gender, Diagnosis, Admission Type, Discharge Destination), interactive Plotly charts, risk scoring calculator, and one-click CSV/MD downloads. |
| **FR-14** | Executed Jupyter Notebook | High | Deliver `notebooks/exploratory_data_analysis.ipynb` executed end-to-end with tables, charts, hypothesis tests, and ML outputs embedded. |
| **FR-15** | Power BI Dashboard Specification | High | Provide 5-page Power BI Star Schema, full DAX measures library, slicer strategy, and layout specifications in `powerbi/dashboard_instructions.md`. |
| **FR-16** | Executive Report & Presentation | High | Generate Markdown executive report, IEEE SRS (`.docx` + `.md`), and 16-slide PowerPoint deck (`.pptx`). |
| **FR-17** | Version Control & GitHub Hosting | High | Maintain clean Git history and host all code, datasets, charts, notebook, SRS, and PPTX at https://github.com/rishabhk45/HCL-TECH26. |

---

## 5. External Interface Requirements

- **User Interfaces:**
  - *Streamlit Web App (`app.py`):* Accessible in any browser or VS Code Simple Browser at `http://localhost:8501`.
  - *Power BI Desktop:* 16:9 canvas (5 interactive pages) ingesting curated CSV tables.
  - *Jupyter Notebook:* Interactive cell-by-cell execution in VS Code or Jupyter Lab.
- **File Interfaces (CSV / Artifacts):**
  - Input: `data/raw_patient_data.csv`
  - Outputs: `data/cleaned_patient_data.csv`, `data/analytics_summary.csv`, `data/model_predictions_test_cohort.csv`, `outputs/model_metrics.csv`, `outputs/trained_readmission_model.joblib`, `outputs/charts/*.png`, `outputs/reports/readmission_executive_report.md`, `docs/SRS_Patient_Readmission_Analysis.docx`, `docs/Patient_Readmission_Analysis_Presentation.pptx`.
- **CLI Interfaces:** `py main.py`, `py -m streamlit run app.py`, `py src/build_full_notebook.py`, `py src/build_srs.py`, `py src/build_presentation.py`.

---

## 6. Data Dictionary (Cleaned Dataset – `14,926` rows × `38` columns)

| Column | Type | Description |
| :--- | :--- | :--- |
| `encounter_id` | String | Unique encounter identifier (`ENC-2000000`..) |
| `patient_id` | String | Patient identifier (`8,088` unique patients) |
| `admission_date` | Date | Admission date (`2025-01-01` to `2026-03-26`) |
| `race`, `gender`, `age_group` | String | Standardized demographic attributes |
| `admission_type`, `admission_source` | String | Acuity & referral origin |
| `discharge_disposition` | String | Destination (`Home`, `SNF`, `Home Health`, `Left AMA`, `Expired`, etc.) |
| `length_of_stay` | Integer | Inpatient days (`1` to `14`, imputed median `4` for invalid rows) |
| `medical_specialty` | String | Admitting specialty (`Unspecified` for missing tokens) |
| `num_lab_procedures`, `num_procedures`, `num_medications` | Integer | Clinical resource utilization counts |
| `number_outpatient`, `number_emergency`, `number_inpatient` | Integer | Historical visits in preceding 12 months |
| `primary_diagnosis`, `secondary_diagnosis`, `additional_diagnosis` | String | ICD-9 grouped diagnostic categories |
| `glucose_test_result`, `hba1c_result` | String | Glycemic lab markers (`None`, `Norm`, `>7`/`>8`, `>200`/`>300`) |
| `insulin_prescribed`, `medication_change`, `diabetes_medication` | String | Pharmacotherapy flags |
| `readmission_status` | String | Target outcome (`<30`, `>30`, `NO`) |
| `readmitted_30d_flag`, `readmitted_overall_flag` | Binary (0/1) | CMS 30-day & overall readmission indicators |
| `readmission_category` | String | Display label (`Readmitted <30 Days`, `Readmitted >30 Days`, `No Readmission`) |
| `total_prior_visits` | Integer | Sum of outpatient + emergency + inpatient visits |
| `high_utilizer_flag`, `has_prior_emergency`, `has_prior_inpatient`, `polypharmacy_flag` | Binary (0/1) | Risk stratification flags (`>=3` prior visits, `>=16` meds) |
| `los_category`, `age_midpoint`, `glycemic_control_status`, `admission_year_month` | Derived | Analytical grouping & temporal columns |

---

## 7. Non-Functional Requirements

- **Reproducibility:** Fixed random seed (`random_state=42`) across data generation, train/test splitting, and ML classifiers.
- **Performance:** Full end-to-end pipeline (`main.py`) executes under 30 seconds locally; Streamlit uses `@st.cache_data` and `@st.cache_resource` for sub-second filter updates.
- **Reliability & Error Handling:** Explicit file-existence checks, type coercion (`errors='coerce'`), structured timestamped logging, and zero silent failures.
- **Maintainability:** Modular `src/` package architecture separating generation, cleaning, feature engineering, EDA, statistical analysis, and ML modeling.
- **Security & Privacy:** 100% synthetic data; zero PII/PHI; `.gitignore` excludes credentials, `.env`, virtual environments, and cache artifacts.
- **Portability:** Cross-compatible paths and verified Windows execution.

---

## 8. Verified Analytical & Machine Learning Results

### 8.1 Core Cohort KPIs
- **Raw → Cleaned Encounters:** `15,042` → **`14,926`** (`42` duplicates removed, `74` invalid genders dropped, `15` invalid LOS imputed)
- **Unique Patients:** **`8,088`**
- **30-Day Readmission Rate:** **`30.91%`** (`4,614` encounters)
- **Overall Readmission Rate:** **`68.46%`** (`10,218` encounters; `>30 Days`: `5,604`, `No Readmission`: `4,708`)
- **Average Length of Stay:** **`4.47 days`** (Median: `4.0 days`)
- **Average Medications:** **`16.02`** (`53.77%` polypharmacy >=16 meds)
- **Average Lab Procedures:** **`43.13`**

### 8.2 Key Statistical Hypothesis Tests (alpha = 0.05)
| Association | Test | Statistic | p-value | Result |
| :--- | :--- | :---: | :---: | :---: |
| Prior Inpatient Visits vs 30D | Mann-Whitney U | `28,183,560.0` | `1.94e-106` | Significant |
| Discharge Disposition vs 30D | Chi-Square | `368.10` | `1.64e-75` | Significant |
| Primary Diagnosis vs 30D | Chi-Square | `89.21` | `6.73e-16` | Significant |
| HbA1c Result vs 30D | Chi-Square | `26.71` | `1.58e-06` | Significant |
| Length of Stay (Readm vs Non) | Welch's t-test | `t = 4.7148` (`4.63` vs `4.39` d) | `2.46e-06` | Significant |
| Medication Change vs 30D | Chi-Square | `22.79` | `1.81e-06` | Significant |

### 8.3 High-Risk Segments
- **Segment A (Cardio-Diabetic + HbA1c >8% or Insulin Adj):** `n = 2,234` | **`38.50%`** 30-day rate
- **Segment B (Age 70+ Discharged to SNF / Home Health):** `n = 1,201` | **`45.80%`** 30-day rate
- **Segment C (Frequent Utilizers: ER >=2 or Inpatient >=1):** `n = 5,730` | **`40.59%`** 30-day rate

### 8.4 Supervised ML Benchmark (Holdout Test Set: `2,986` encounters, `54` features)
| Model | Accuracy | Precision | Recall | F1 Score | ROC-AUC |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Logistic Regression (Balanced)** | `0.6390` | `0.4357` | **`0.5688`** | **`0.4934`** | **`0.6645`** |
| **Decision Tree** | **`0.6507`** | `0.4339` | `0.4269` | `0.4304` | `0.6399` |
| **Random Forest** | `0.6433` | `0.4304` | `0.4756` | `0.4519` | `0.6520` |

**Top 5 Random Forest Features:** `utilization_severity_score` (0.134), `number_inpatient` (0.081), `has_prior_inpatient` (0.067), `lab_intensity_ratio` (0.055), `clinical_vulnerability_score` (0.054).

---

## 9. Verification & Testing Matrix

| Test ID | Component | Validation Check | Status |
| :---: | :--- | :--- | :---: |
| **TC-01** | Data Generation | Generates `15,042` rows with expected columns and seeded anomalies | Passed |
| **TC-02** | Data Cleaning | Removes 42 dupes, 74 invalid genders, imputes 15 invalid LOS, `Expired` readmission = 0% | Passed |
| **TC-03** | Feature Engineering | Produces 54 leakage-free predictors; stratified 80/20 split (`11,940` / `2,986`) | Passed |
| **TC-04** | EDA & Reporting | Exports 12 PNG charts, `analytics_summary.csv` (62 rows), and Markdown report | Passed |
| **TC-05** | ML Training | Trains 3 models, exports `model_metrics.csv`, 3 charts, `.joblib`, and test predictions CSV | Passed |
| **TC-06** | Master Pipeline | `py main.py` completes cleanly end-to-end with exit code 0 | Passed |
| **TC-07** | Jupyter Notebook | `exploratory_data_analysis.ipynb` executes all cells with zero errors | Passed |
| **TC-08** | Streamlit App | Serves interactive 6-tab UI cleanly at `http://localhost:8501` | Passed |
| **TC-09** | GitHub Repository | All deliverables pushed to `https://github.com/rishabhk45/HCL-TECH26` on branch `main` | Passed |

---

## 10. HCL Tech Submission Checklist

- [x] Python IPYNB Notebook (executed with real outputs & charts): `notebooks/exploratory_data_analysis.ipynb`
- [x] Separate SRS File (`.docx` & `.md`): `docs/SRS_Patient_Readmission_Analysis.docx`
- [x] GitHub Repository Link added to SRS: [https://github.com/rishabhk45/HCL-TECH26](https://github.com/rishabhk45/HCL-TECH26)
- [x] PowerPoint Presentation (`.pptx`): `docs/Patient_Readmission_Analysis_Presentation.pptx`
- [x] Code & Deliverables Uploaded on GitHub: [https://github.com/rishabhk45/HCL-TECH26](https://github.com/rishabhk45/HCL-TECH26)
- [ ] Right-corner details from Excel file (awaiting Excel file upload/text from user)
