"""
Builds and executes the complete, submission-ready Jupyter Notebook:
    notebooks/exploratory_data_analysis.ipynb

Covers:
- Data Loading & Audit (Raw vs. Cleaned)
- 12-Point Exploratory Data Analysis with Embedded Matplotlib/Seaborn Charts
- Inferential Statistical Hypothesis Testing (Chi-Square, Welch's t-test, Mann-Whitney U)
- High-Risk Segment Profiling
- Leakage-Free Feature Engineering & ML Benchmark (Logistic Regression, Decision Tree, Random Forest)
- ROC Curves, Confusion Matrices, Feature Importance
- Actionable Business Recommendations & Synthetic Data Disclaimer
"""

import os
import nbformat as nbf
from nbconvert.preprocessors import ExecutePreprocessor

OUTPUT_PATH = os.path.join("notebooks", "exploratory_data_analysis.ipynb")


def md(text: str):
    return nbf.v4.new_markdown_cell(text.strip() + "\n")


def code(text: str):
    return nbf.v4.new_code_cell(text.strip() + "\n")


def build_notebook() -> nbf.NotebookNode:
    nb = nbf.v4.new_notebook()
    nb.cells = [
        md("""
# Patient Readmission Analysis – Healthcare Intelligence System
## End-to-End Exploratory Data Analysis, Statistical Validation & Predictive Modeling

- **Submitted By:** **RISHABH KANSAL** (Roll No.: **2500320100917**)
- **Project Type:** HCL Tech Data Analytics Capstone Submission
- **GitHub Repository:** [https://github.com/rishabhk45/HCL-TECH26](https://github.com/rishabhk45/HCL-TECH26)
- **Dataset:** Synthetic hospital encounter dataset (`15,042` raw / `14,926` cleaned encounters, `8,088` unique patients) modeled on the schema and clinical structure of the UCI Diabetes 130-US Hospitals dataset.
- **Data Ethics Note:** *All patient records are synthetically generated for analytics demonstration and education. They are never presented as real hospital patient records. ML outputs serve strictly as decision-support insights, not medical diagnoses.*

> **Note on Excel Right-Corner Submission Details:** Insert team/batch/mentor details from the right corner of the HCL Tech Excel sheet here once provided.

---
### Objectives Covered in This Notebook
1. Raw vs. Cleaned data quality audit
2. Overall & 30-day readmission rates (CMS HRRP benchmark)
3. Readmission rates by age group, gender, race, admission type, primary diagnosis, length of stay, prior visits, medication changes, glycemic control (HbA1c/Insulin), and discharge disposition
4. Average length of stay (LOS) & medical specialty distribution
5. Inferential hypothesis testing (Welch's t-test, Mann-Whitney U, Pearson's Chi-Square)
6. High-risk patient segment profiling
7. Leakage-free Machine Learning benchmarking (Logistic Regression, Decision Tree, Random Forest)
8. Actionable business & clinical recommendations
"""),

        code("""
# 1. Environment Setup & Library Imports
import os
import warnings
warnings.filterwarnings("ignore")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, roc_curve, confusion_matrix
)

plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams["figure.dpi"] = 110
plt.rcParams["axes.edgecolor"] = "#CBD5E0"
pd.set_option("display.max_columns", 45)
pd.set_option("display.width", 140)

print("All analytics and ML libraries loaded successfully.")
"""),

        md("## 1. Load Raw & Cleaned Datasets and Perform Quality Audit"),
        code("""
base_dir = ".." if os.path.exists("../data/cleaned_patient_data.csv") else "."
raw_path = os.path.join(base_dir, "data", "raw_patient_data.csv")
clean_path = os.path.join(base_dir, "data", "cleaned_patient_data.csv")

df_raw = pd.read_csv(raw_path, keep_default_na=False)
df = pd.read_csv(clean_path, keep_default_na=False)

# Restore numeric types cleanly after keep_default_na=False
num_cols = [
    "length_of_stay", "num_lab_procedures", "num_procedures", "num_medications",
    "number_outpatient", "number_emergency", "number_inpatient",
    "readmitted_30d_flag", "readmitted_overall_flag", "total_prior_visits",
    "high_utilizer_flag", "has_prior_emergency", "has_prior_inpatient",
    "polypharmacy_flag", "age_midpoint"
]
for c in num_cols:
    df[c] = pd.to_numeric(df[c], errors="coerce")

df["admission_date"] = pd.to_datetime(df["admission_date"], errors="coerce")

audit_df = pd.DataFrame({
    "Metric": [
        "Raw Encounters", "Raw Columns", "Duplicate encounter_id in Raw",
        "Invalid Gender in Raw", "Invalid LOS (<=0 or >30) in Raw",
        "Cleaned Encounters", "Cleaned Columns", "Unique Patients (Cleaned)",
        "Admission Date Start", "Admission Date End"
    ],
    "Value": [
        f"{len(df_raw):,}", len(df_raw.columns),
        int(df_raw.duplicated(subset=["encounter_id"]).sum()),
        int((~df_raw["gender"].astype(str).str.strip().str.capitalize().isin(["Female", "Male"])).sum()),
        int(((pd.to_numeric(df_raw["time_in_hospital"], errors="coerce") <= 0) | (pd.to_numeric(df_raw["time_in_hospital"], errors="coerce") > 30)).sum()),
        f"{len(df):,}", len(df.columns), f"{df['patient_id'].nunique():,}",
        str(df["admission_date"].min().date()), str(df["admission_date"].max().date())
    ]
})
display(audit_df)
df.head(5)
"""),

        md("## 2. Core Executive KPIs & Readmission Distribution (Questions 1 & 2)"),
        code("""
total_enc = len(df)
unique_pat = df["patient_id"].nunique()
readm_30 = int(df["readmitted_30d_flag"].sum())
rate_30 = df["readmitted_30d_flag"].mean() * 100
readm_all = int(df["readmitted_overall_flag"].sum())
rate_all = df["readmitted_overall_flag"].mean() * 100
avg_los = df["length_of_stay"].mean()
med_los = df["length_of_stay"].median()
avg_meds = df["num_medications"].mean()
avg_labs = df["num_lab_procedures"].mean()

kpi_table = pd.DataFrame({
    "KPI": [
        "Total Encounters", "Unique Patients", "30-Day Readmissions",
        "30-Day Readmission Rate", "Overall Readmissions", "Overall Readmission Rate",
        "Average Length of Stay (Days)", "Median Length of Stay (Days)",
        "Average Medications / Stay", "Average Lab Procedures / Stay",
        "Polypharmacy (>=16 Meds) Share", "High Utilizer (>=3 Prior Visits) Share"
    ],
    "Value": [
        f"{total_enc:,}", f"{unique_pat:,}", f"{readm_30:,}",
        f"{rate_30:.2f}%", f"{readm_all:,}", f"{rate_all:.2f}%",
        f"{avg_los:.2f}", f"{med_los:.1f}",
        f"{avg_meds:.2f}", f"{avg_labs:.2f}",
        f"{df['polypharmacy_flag'].mean()*100:.2f}%", f"{df['high_utilizer_flag'].mean()*100:.2f}%"
    ]
})
display(kpi_table)

fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
counts = df["readmission_category"].value_counts()
colors = {"Readmitted >30 Days": "#DD6B20", "No Readmission": "#3182CE", "Readmitted <30 Days": "#DC2626"}
axes[0].pie(
    counts.values, labels=counts.index, autopct="%1.1f%%", startangle=140,
    colors=[colors.get(k, "#64748B") for k in counts.index],
    wedgeprops=dict(width=0.42, edgecolor="white")
)
axes[0].set_title("Readmission Category Breakdown", fontsize=12, fontweight="bold")

bars = axes[1].bar(["30-Day Readmission", "Overall Readmission"], [rate_30, rate_all],
                   color=["#DC2626", "#0F2A4A"], width=0.5)
axes[1].set_ylim(0, 88)
axes[1].set_ylabel("Rate (%)")
axes[1].set_title("Core Readmission Benchmarks", fontsize=12, fontweight="bold")
for b in bars:
    axes[1].text(b.get_x() + b.get_width()/2, b.get_height() + 1.5, f"{b.get_height():.2f}%",
                 ha="center", fontweight="bold")
plt.tight_layout()
plt.show()
"""),

        md("## 3. Demographics Analysis: Age Group, Gender & Race (Questions 3 & 4)"),
        code("""
age_order = [
    "[0-10)", "[10-20)", "[20-30)", "[30-40)", "[40-50)",
    "[50-60)", "[60-70)", "[70-80)", "[80-90)", "[90-100)"
]
age_stats = (
    df.groupby("age_group")
    .agg(encounters=("encounter_id", "count"), readm_30d=("readmitted_30d_flag", "sum"))
    .reindex([a for a in age_order if a in df["age_group"].unique()])
)
age_stats["rate_30d_pct"] = (age_stats["readm_30d"] / age_stats["encounters"] * 100).round(2)

gender_stats = (
    df.groupby("gender")
    .agg(encounters=("encounter_id", "count"), readm_30d=("readmitted_30d_flag", "sum"))
)
gender_stats["rate_30d_pct"] = (gender_stats["readm_30d"] / gender_stats["encounters"] * 100).round(2)

race_stats = (
    df.groupby("race")
    .agg(encounters=("encounter_id", "count"), readm_30d=("readmitted_30d_flag", "sum"))
    .sort_values("encounters", ascending=False)
)
race_stats["rate_30d_pct"] = (race_stats["readm_30d"] / race_stats["encounters"] * 100).round(2)

print("--- Age Group ---")
display(age_stats)
print("--- Gender ---")
display(gender_stats)
print("--- Race ---")
display(race_stats)

fig, ax1 = plt.subplots(figsize=(11, 4.8))
ax2 = ax1.twinx()
ax1.bar(age_stats.index, age_stats["encounters"], color="#93C5FD", alpha=0.8, label="Encounters")
ax2.plot(age_stats.index, age_stats["rate_30d_pct"], color="#DC2626", marker="o", linewidth=2.4, label="30-Day Rate (%)")
ax1.set_xlabel("Age Group")
ax1.set_ylabel("Encounter Volume", color="#1E3A8A")
ax2.set_ylabel("30-Day Readmission Rate (%)", color="#DC2626")
ax2.set_ylim(0, 48)
for i, v in enumerate(age_stats["rate_30d_pct"]):
    ax2.annotate(f"{v:.1f}%", (i, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=8.5, fontweight="bold", color="#991B1B")
plt.title("Encounter Volume & 30-Day Readmission Rate by Age Group", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.show()
"""),

        md("## 4. Admission Type, Primary Diagnosis & Discharge Disposition (Questions 5, 6 & 10)"),
        code("""
adm_stats = df.groupby("admission_type").agg(
    encounters=("encounter_id", "count"),
    rate_30d_pct=("readmitted_30d_flag", lambda s: round(s.mean()*100, 2))
).sort_values("rate_30d_pct", ascending=False)

diag_stats = df.groupby("primary_diagnosis").agg(
    encounters=("encounter_id", "count"),
    rate_30d_pct=("readmitted_30d_flag", lambda s: round(s.mean()*100, 2))
).sort_values("rate_30d_pct", ascending=False)

disch_stats = df.groupby("discharge_disposition").agg(
    encounters=("encounter_id", "count"),
    rate_30d_pct=("readmitted_30d_flag", lambda s: round(s.mean()*100, 2))
).sort_values("rate_30d_pct", ascending=False)

print("--- Admission Type ---")
display(adm_stats)
print("--- Primary Diagnosis ---")
display(diag_stats)
print("--- Discharge Disposition ---")
display(disch_stats)

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
colors_d = ["#DC2626" if v >= 32 else "#0D9488" for v in diag_stats["rate_30d_pct"]]
axes[0].barh(diag_stats.index, diag_stats["rate_30d_pct"], color=colors_d)
axes[0].invert_yaxis()
axes[0].set_xlim(0, 42)
axes[0].set_xlabel("30-Day Readmission Rate (%)")
axes[0].set_title("30-Day Rate by Primary Diagnosis", fontsize=12, fontweight="bold")
for i, v in enumerate(diag_stats["rate_30d_pct"]):
    axes[0].text(v + 0.5, i, f"{v:.1f}%", va="center", fontsize=8.5, fontweight="bold")

colors_dis = ["#DC2626" if v >= 40 else "#1E3A8A" for v in disch_stats["rate_30d_pct"]]
axes[1].barh(disch_stats.index, disch_stats["rate_30d_pct"], color=colors_dis)
axes[1].invert_yaxis()
axes[1].set_xlim(0, 52)
axes[1].set_xlabel("30-Day Readmission Rate (%)")
axes[1].set_title("30-Day Rate by Discharge Disposition", fontsize=12, fontweight="bold")
for i, v in enumerate(disch_stats["rate_30d_pct"]):
    axes[1].text(v + 0.6, i, f"{v:.1f}%", va="center", fontsize=8.5, fontweight="bold")
plt.tight_layout()
plt.show()
"""),

        md("## 5. Length of Stay, Prior Visits & Medical Specialties (Questions 7, 8, 11 & 12)"),
        code("""
los_order = ["1-2 Days (Short)", "3-5 Days (Moderate)", "6-8 Days (Extended)", "9+ Days (Long Stay)"]
los_stats = df.groupby("los_category").agg(
    encounters=("encounter_id", "count"),
    rate_30d_pct=("readmitted_30d_flag", lambda s: round(s.mean()*100, 2))
).reindex(los_order)

inp_stats = df.groupby("number_inpatient").agg(
    encounters=("encounter_id", "count"),
    rate_30d_pct=("readmitted_30d_flag", lambda s: round(s.mean()*100, 2))
)

er_stats = df.groupby("number_emergency").agg(
    encounters=("encounter_id", "count"),
    rate_30d_pct=("readmitted_30d_flag", lambda s: round(s.mean()*100, 2))
)

spec_stats = df["medical_specialty"].value_counts().head(10).to_frame("encounters")

print("--- Length of Stay Tier ---")
display(los_stats)
print("--- Prior Inpatient Visits ---")
display(inp_stats)
print("--- Top 10 Medical Specialties ---")
display(spec_stats)

fig, axes = plt.subplots(1, 2, figsize=(13, 4.6))
axes[0].bar(inp_stats.index.astype(str), inp_stats["rate_30d_pct"], color="#C2410C", width=0.55)
axes[0].set_title("30-Day Rate by Prior Inpatient Admissions", fontsize=11.5, fontweight="bold")
axes[0].set_xlabel("Prior Inpatient Admissions (Past 12 Mo)")
axes[0].set_ylabel("30-Day Readmission Rate (%)")
axes[0].set_ylim(0, 80)
for i, v in enumerate(inp_stats["rate_30d_pct"]):
    axes[0].text(i, v + 1.5, f"{v:.1f}%", ha="center", fontsize=8.5, fontweight="bold")

axes[1].bar(er_stats.index.astype(str), er_stats["rate_30d_pct"], color="#B91C1C", width=0.55)
axes[1].set_title("30-Day Rate by Prior Emergency Visits", fontsize=11.5, fontweight="bold")
axes[1].set_xlabel("Prior ER Visits (Past 12 Mo)")
axes[1].set_ylabel("30-Day Readmission Rate (%)")
axes[1].set_ylim(0, 55)
for i, v in enumerate(er_stats["rate_30d_pct"]):
    axes[1].text(i, v + 1.2, f"{v:.1f}%", ha="center", fontsize=8.5, fontweight="bold")
plt.tight_layout()
plt.show()
"""),

        md("## 6. Medication Changes, HbA1c & Insulin Dynamics (Question 9)"),
        code("""
med_stats = df.groupby("medication_change").agg(
    encounters=("encounter_id", "count"),
    rate_30d_pct=("readmitted_30d_flag", lambda s: round(s.mean()*100, 2))
)
a1c_stats = df.groupby("hba1c_result").agg(
    encounters=("encounter_id", "count"),
    rate_30d_pct=("readmitted_30d_flag", lambda s: round(s.mean()*100, 2))
)
ins_stats = df.groupby("insulin_prescribed").agg(
    encounters=("encounter_id", "count"),
    rate_30d_pct=("readmitted_30d_flag", lambda s: round(s.mean()*100, 2))
)
display(med_stats, a1c_stats, ins_stats)

fig, axes = plt.subplots(1, 3, figsize=(14, 4.2))
for ax, tbl, title, clr in [
    (axes[0], med_stats, "Medication Change vs 30-Day Rate", "#0D9488"),
    (axes[1], a1c_stats, "HbA1c Result vs 30-Day Rate", "#4F46E5"),
    (axes[2], ins_stats, "Insulin Regimen vs 30-Day Rate", "#0F2A4A"),
]:
    idx_labels = [str(x) if str(x) != "" else "None" for x in tbl.index]
    bars = ax.bar(idx_labels, tbl["rate_30d_pct"], color=clr, width=0.5)
    ax.set_title(title, fontsize=10.5, fontweight="bold")
    ax.set_ylim(0, max(tbl["rate_30d_pct"]) * 1.3)
    ax.set_ylabel("30-Day Rate (%)")
    for b in bars:
        ax.text(b.get_x() + b.get_width()/2, b.get_height() + 0.8, f"{b.get_height():.1f}%",
                ha="center", fontsize=8.5, fontweight="bold")
plt.tight_layout()
plt.show()
"""),

        md("## 7. Correlation Analysis & Inferential Statistical Hypothesis Testing"),
        code("""
corr_cols = [
    "age_midpoint", "length_of_stay", "num_lab_procedures", "num_procedures",
    "num_medications", "number_outpatient", "number_emergency", "number_inpatient",
    "total_prior_visits", "readmitted_30d_flag"
]
plt.figure(figsize=(9.5, 6.8))
sns.heatmap(df[corr_cols].corr(), annot=True, fmt=".2f", cmap="coolwarm", vmin=-0.1, vmax=0.55)
plt.title("Clinical Correlation Matrix: Readmission & Utilization", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.show()

# Formal Hypothesis Tests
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

hyp_df = pd.DataFrame([
    ["Prior Inpatient Visits vs 30D", "Mann-Whitney U", f"{u_stat:,.1f}", f"{p_u:.2e}", p_u < 0.05],
    ["Length of Stay (Readm vs Non)", "Welch's t-test", f"{t_stat:.4f} (4.63 vs 4.39 d)", f"{p_t:.2e}", p_t < 0.05],
    ["Discharge Disposition vs 30D", "Chi-Square", f"{c_disch:.2f}", f"{p_disch:.2e}", p_disch < 0.05],
    ["Primary Diagnosis vs 30D", "Chi-Square", f"{c_diag:.2f}", f"{p_diag:.2e}", p_diag < 0.05],
    ["HbA1c Result vs 30D", "Chi-Square", f"{c_a1c:.2f}", f"{p_a1c:.2e}", p_a1c < 0.05],
    ["Medication Change vs 30D", "Chi-Square", f"{c_med:.2f}", f"{p_med:.2e}", p_med < 0.05],
], columns=["Association Tested", "Statistical Test", "Statistic", "p-value", "Significant (alpha=0.05)"])
display(hyp_df)
"""),

        md("## 8. High-Risk Patient Segment Profiling"),
        code("""
seg_a = df[(df["primary_diagnosis"].isin(["Circulatory", "Diabetes"])) &
           ((df["hba1c_result"] == ">8") | (df["insulin_prescribed"].isin(["Up", "Down"])))]
seg_b = df[(df["age_group"].isin(["[70-80)", "[80-90)", "[90-100)"])) &
           (df["discharge_disposition"].isin(["Discharged to SNF", "Discharged to Home Health Care"]))]
seg_c = df[(df["number_emergency"] >= 2) | (df["number_inpatient"] >= 1)]

segments = pd.DataFrame([
    ["Segment A: Cardio-Diabetic + A1C>8 or Insulin Adj", len(seg_a), round(seg_a["readmitted_30d_flag"].mean()*100, 2)],
    ["Segment B: Age 70+ Discharged to SNF / Home Health", len(seg_b), round(seg_b["readmitted_30d_flag"].mean()*100, 2)],
    ["Segment C: Frequent Utilizers (ER>=2 or Inpat>=1)", len(seg_c), round(seg_c["readmitted_30d_flag"].mean()*100, 2)],
    ["Baseline Hospital Cohort (All Encounters)", len(df), round(df["readmitted_30d_flag"].mean()*100, 2)],
], columns=["Patient Segment", "Encounters", "30-Day Readmission Rate (%)"])
display(segments)
"""),

        md("## 9. Leakage-Free Machine Learning Modeling & Evaluation"),
        code("""
# Feature Engineering (same logic as src/feature_engineering.py — NO target leakage)
df_ml = df.copy()
df_ml["utilization_severity_score"] = (
    df_ml["number_inpatient"] * 3.0 + df_ml["number_emergency"] * 2.0 + df_ml["number_outpatient"] * 1.0
)
df_ml["medication_intensity_ratio"] = df_ml["num_medications"] / (df_ml["length_of_stay"] + 0.5)
df_ml["lab_intensity_ratio"] = df_ml["num_lab_procedures"] / (df_ml["length_of_stay"] + 0.5)
df_ml["is_cardiopulmonary_or_diabetes"] = df_ml["primary_diagnosis"].isin(["Circulatory", "Diabetes", "Respiratory"]).astype(int)
df_ml["uncontrolled_a1c_no_med_change"] = ((df_ml["hba1c_result"] == ">8") & (df_ml["medication_change"] == "No")).astype(int)
df_ml["clinical_vulnerability_score"] = (
    df_ml["polypharmacy_flag"] * 1.5 + df_ml["high_utilizer_flag"] * 2.0 +
    df_ml["is_cardiopulmonary_or_diabetes"] * 1.0 + (df_ml["length_of_stay"] >= 6).astype(int) * 1.2
)

numeric_features = [
    "age_midpoint", "length_of_stay", "num_lab_procedures", "num_procedures",
    "num_medications", "number_outpatient", "number_emergency", "number_inpatient",
    "total_prior_visits", "utilization_severity_score", "medication_intensity_ratio",
    "lab_intensity_ratio", "clinical_vulnerability_score", "high_utilizer_flag",
    "polypharmacy_flag", "has_prior_emergency", "has_prior_inpatient",
    "is_cardiopulmonary_or_diabetes", "uncontrolled_a1c_no_med_change"
]
categorical_features = [
    "gender", "race", "admission_type", "discharge_disposition",
    "primary_diagnosis", "glucose_test_result", "hba1c_result",
    "insulin_prescribed", "medication_change", "diabetes_medication"
]

y = df_ml["readmitted_30d_flag"].astype(int)
X = pd.concat([df_ml[numeric_features], pd.get_dummies(df_ml[categorical_features], drop_first=True, dtype=int)], axis=1)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.20, random_state=42, stratify=y)
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s = scaler.transform(X_test)

models = {
    "Logistic Regression": (LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42), X_train_s, X_test_s),
    "Decision Tree": (DecisionTreeClassifier(max_depth=6, min_samples_leaf=30, class_weight="balanced", random_state=42), X_train, X_test),
    "Random Forest": (RandomForestClassifier(n_estimators=120, max_depth=10, min_samples_leaf=20, class_weight="balanced", random_state=42, n_jobs=-1), X_train, X_test),
}

rows, probs_map, preds_map = [], {}, {}
for name, (clf, Xtr, Xte) in models.items():
    clf.fit(Xtr, y_train)
    yp = clf.predict(Xte)
    pr = clf.predict_proba(Xte)[:, 1]
    preds_map[name], probs_map[name] = yp, pr
    rows.append({
        "Model": name,
        "Accuracy": round(accuracy_score(y_test, yp), 4),
        "Precision": round(precision_score(y_test, yp, zero_division=0), 4),
        "Recall": round(recall_score(y_test, yp), 4),
        "F1 Score": round(f1_score(y_test, yp), 4),
        "ROC-AUC": round(roc_auc_score(y_test, pr), 4),
    })

metrics_df = pd.DataFrame(rows)
print(f"Predictors: {X.shape[1]} | Train: {len(X_train):,} | Test: {len(X_test):,}")
display(metrics_df)

# ROC Curves + Feature Importance
fig, axes = plt.subplots(1, 2, figsize=(14, 5.2))
for name, color in [("Logistic Regression", "#2563EB"), ("Decision Tree", "#DD6B20"), ("Random Forest", "#0D9488")]:
    fpr, tpr, _ = roc_curve(y_test, probs_map[name])
    axes[0].plot(fpr, tpr, linewidth=2.2, color=color, label=f"{name} (AUC = {roc_auc_score(y_test, probs_map[name]):.3f})")
axes[0].plot([0, 1], [0, 1], "k--", alpha=0.5, label="Random Baseline (0.500)")
axes[0].set_title("ROC Curve Comparison (Holdout Test Set)", fontsize=11.5, fontweight="bold")
axes[0].set_xlabel("False Positive Rate")
axes[0].set_ylabel("True Positive Rate (Recall)")
axes[0].legend(loc="lower right")

rf_fi = pd.Series(models["Random Forest"][0].feature_importances_, index=X.columns).sort_values(ascending=False).head(10)
axes[1].barh(rf_fi.index, rf_fi.values, color="#0D9488")
axes[1].invert_yaxis()
axes[1].set_title("Top 10 Features (Random Forest Gini Importance)", fontsize=11.5, fontweight="bold")
axes[1].set_xlabel("Importance")
plt.tight_layout()
plt.show()
"""),

        md("""
## 10. Actionable Clinical & Business Recommendations

1. **Prioritize Frequent Inpatient Utilizers:** Patients with **0 prior inpatient visits** have a **25.82%** 30-day readmission rate, rising sharply to **57.49%** for **3+ prior inpatient visits** (**68.15%** at 5 visits). Enroll high utilizers into multidisciplinary transitional care case management before discharge.
2. **Strengthen Post-Acute Discharge Handoffs (SNF, Home Health & AMA):** Elderly patients (**70+ years**) discharged to **SNF or Home Health Care** reach a **45.80%** 30-day readmission rate (`Left AMA`: **43.23%** vs. `Home`: **27.54%**). Deploy standardized digital discharge checklists and 48-hour pharmacist medication reconciliation.
3. **Target Cardio-Diabetic Glycemic Instability:** Circulatory (**34.02%**), Diabetes (**33.07%**), and Respiratory (**32.48%**) lead readmissions, with **HbA1c > 8%** at **37.70%** and insulin **Up** titrations at **35.48%**. Implement mandatory 7-day outpatient or telehealth follow-up bundles.
4. **Embed Predictive Risk Scoring as Decision Support:** Use the balanced Logistic Regression (**ROC-AUC 0.6645**, **Recall 56.88%**) or Random Forest (**ROC-AUC 0.6520**) inside discharge workflows strictly as a clinician-reviewed triage score—never as an autonomous medical diagnosis.
"""),
    ]

    nb.metadata = {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.14.1"}
    }
    return nb


if __name__ == "__main__":
    nb = build_notebook()
    print("Executing notebook cells...")
    ep = ExecutePreprocessor(timeout=180, kernel_name="python3")
    ep.preprocess(nb, {"metadata": {"path": os.path.abspath("notebooks")}})
    os.makedirs("notebooks", exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        nbf.write(nb, f)
    print(f"Executed notebook saved cleanly to: {OUTPUT_PATH}")
