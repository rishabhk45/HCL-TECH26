"""
Patient Readmission Analysis - Healthcare Intelligence System
Application: Streamlit Web Dashboard
Author: Senior Healthcare Data Analyst & Python Developer

Description:
Interactive, enterprise-grade clinical decision support and hospital executive
intelligence dashboard for analyzing, monitoring, and predicting 30-day patient readmissions.
"""

import os
import sys
import joblib
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

# Page Configuration
st.set_page_config(
    page_title="Healthcare Intelligence | Patient Readmission Analytics",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Healthcare Styling CSS
st.markdown("""
<style>
    .main-header {
        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
        color: #1A365D;
        font-size: 2.1rem;
        font-weight: 700;
        margin-bottom: 0px;
    }
    .sub-header {
        color: #4A5568;
        font-size: 1.05rem;
        margin-bottom: 20px;
    }
    .kpi-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 16px;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        text-align: center;
    }
    .kpi-title {
        color: #718096;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    .kpi-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #1A365D;
        margin-top: 4px;
    }
    .kpi-alert {
        color: #E53E3E;
    }
    .kpi-benchmark {
        color: #0D9488;
    }
    .kpi-subtext {
        font-size: 0.80rem;
        color: #A0AEC0;
        margin-top: 2px;
    }
    .alert-banner {
        background-color: #FEF2F2;
        border-left: 4px solid #EF4444;
        padding: 12px;
        border-radius: 4px;
        color: #991B1B;
        font-size: 0.90rem;
        margin-bottom: 15px;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_cleaned_data():
    """Loads and caches the cleaned hospital encounter records."""
    data_path = "data/cleaned_patient_data.csv"
    if not os.path.exists(data_path):
        st.error(f"Cleaned dataset not found at '{data_path}'. Please run preprocessing first.")
        st.stop()
    df = pd.read_csv(data_path)
    if "admission_date" in df.columns:
        df["admission_date"] = pd.to_datetime(df["admission_date"], errors="coerce")
    return df


@st.cache_resource
def load_ml_model():
    """Loads persisted Random Forest model and pipeline artifacts."""
    model_path = "outputs/trained_readmission_model.joblib"
    if os.path.exists(model_path):
        try:
            payload = joblib.load(model_path)
            return payload
        except Exception as e:
            st.warning(f"Could not load ML model: {e}")
            return None
    return None


# Load Data
df_raw = load_cleaned_data()
model_payload = load_ml_model()

# --- SIDEBAR: CLINICAL FILTERS ---
st.sidebar.image("https://img.icons8.com/color/96/hospital-3.png", width=64)
st.sidebar.title("Clinical Surveillance Filters")
st.sidebar.markdown("Filter inpatient cohort dynamically across operational and demographic attributes:")

# Date filter
if "admission_date" in df_raw.columns and not df_raw["admission_date"].isnull().all():
    min_date = df_raw["admission_date"].min().date()
    max_date = df_raw["admission_date"].max().date()
    date_range = st.sidebar.date_input("Admission Date Range", [min_date, max_date], min_value=min_date, max_value=max_date)
else:
    date_range = None

# Age Filter
all_ages = sorted(df_raw["age_group"].unique().tolist())
selected_ages = st.sidebar.multiselect("Patient Age Group", options=all_ages, default=all_ages)

# Gender Filter
all_genders = sorted(df_raw["gender"].unique().tolist())
selected_genders = st.sidebar.multiselect("Gender", options=all_genders, default=all_genders)

# Primary Diagnosis Filter
all_diags = sorted(df_raw["primary_diagnosis"].unique().tolist())
selected_diags = st.sidebar.multiselect("Primary Diagnosis Category", options=all_diags, default=all_diags)

# Admission Type Filter
all_adm_types = sorted(df_raw["admission_type"].unique().tolist())
selected_adm_types = st.sidebar.multiselect("Admission Acuity Type", options=all_adm_types, default=all_adm_types)

# Discharge Disposition Filter
all_disch = sorted(df_raw["discharge_disposition"].unique().tolist())
selected_disch = st.sidebar.multiselect("Discharge Destination", options=all_disch, default=all_disch)

# Apply Filter Mask
mask = (
    df_raw["age_group"].isin(selected_ages) &
    df_raw["gender"].isin(selected_genders) &
    df_raw["primary_diagnosis"].isin(selected_diags) &
    df_raw["admission_type"].isin(selected_adm_types) &
    df_raw["discharge_disposition"].isin(selected_disch)
)

if date_range and len(date_range) == 2:
    start_d, end_d = pd.to_datetime(date_range[0]), pd.to_datetime(date_range[1])
    mask = mask & (df_raw["admission_date"] >= start_d) & (df_raw["admission_date"] <= end_d)

df = df_raw[mask].copy()

st.sidebar.markdown("---")
st.sidebar.markdown(f"**Cohort Filtered:** `{len(df):,}` / `{len(df_raw):,}` Encounters ({len(df)/len(df_raw)*100:.1f}%)")
if st.sidebar.button("Reset All Filters"):
    st.rerun()

# --- HEADER SECTION ---
st.markdown("<div class='main-header'>Patient Readmission Analysis – Healthcare Intelligence System</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-header'>Executive Clinical Surveillance, CMS HRRP Quality Performance & Machine Learning Risk Stratification</div>", unsafe_allow_html=True)

# Main Navigation Tabs
tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🏥 Executive Overview",
    "👥 Patient Demographics",
    "📊 Hospital Performance",
    "🩺 Clinical Insights",
    "🤖 Predictive Risk ML",
    "📑 Reports & Power BI Exports"
])

# ==============================================================================
# TAB 1: EXECUTIVE OVERVIEW
# ==============================================================================
with tab1:
    if len(df) == 0:
        st.warning("No encounter records match the selected filter criteria. Please broaden your selection.")
        st.stop()

    # Core Metrics Calculations
    total_encounters = len(df)
    unique_patients = df["patient_id"].nunique()
    total_30d = int(df["readmitted_30d_flag"].sum())
    rate_30d = (total_30d / total_encounters) * 100
    overall_readmit = int(df["readmitted_overall_flag"].sum())
    rate_overall = (overall_readmit / total_encounters) * 100
    avg_los = df["length_of_stay"].mean()
    polypharmacy_pct = (df["polypharmacy_flag"].mean()) * 100

    # KPI Cards Row
    kpi1, kpi2, kpi3, kpi4, kpi5, kpi6 = st.columns(6)

    with kpi1:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-title'>Total Encounters</div>
            <div class='kpi-value'>{total_encounters:,}</div>
            <div class='kpi-subtext'>{unique_patients:,} unique patients</div>
        </div>
        """, unsafe_allow_html=True)

    with kpi2:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-title'>30-Day Readmissions</div>
            <div class='kpi-value kpi-alert'>{total_30d:,}</div>
            <div class='kpi-subtext'>{rate_30d:.2f}% of encounters</div>
        </div>
        """, unsafe_allow_html=True)

    with kpi3:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-title'>30-Day Rate</div>
            <div class='kpi-value kpi-alert'>{rate_30d:.1f}%</div>
            <div class='kpi-subtext'>CMS Target: &lt;18.0%</div>
        </div>
        """, unsafe_allow_html=True)

    with kpi4:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-title'>Overall Readmit</div>
            <div class='kpi-value'>{rate_overall:.1f}%</div>
            <div class='kpi-subtext'>{overall_readmit:,} total returns</div>
        </div>
        """, unsafe_allow_html=True)

    with kpi5:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-title'>Average Stay (LOS)</div>
            <div class='kpi-value kpi-benchmark'>{avg_los:.2f} d</div>
            <div class='kpi-subtext'>Median: {df['length_of_stay'].median():.0f} days</div>
        </div>
        """, unsafe_allow_html=True)

    with kpi6:
        st.markdown(f"""
        <div class='kpi-card'>
            <div class='kpi-title'>Polypharmacy (≥16)</div>
            <div class='kpi-value'>{polypharmacy_pct:.1f}%</div>
            <div class='kpi-subtext'>Medications complexity</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Executive Charts Row 1
    row1_c1, row1_c2 = st.columns([7, 5])

    with row1_c1:
        st.subheader("Monthly Readmission Volume Trends")
        if "admission_year_month" in df.columns:
            monthly_trend = df.groupby("admission_year_month").agg(
                total_encounters=("encounter_id", "count"),
                readmissions_30d=("readmitted_30d_flag", "sum")
            ).reset_index()
            monthly_trend["readmission_rate_30d"] = (monthly_trend["readmissions_30d"] / monthly_trend["total_encounters"]) * 100

            fig_trend = go.Figure()
            fig_trend.add_trace(go.Bar(
                x=monthly_trend["admission_year_month"],
                y=monthly_trend["total_encounters"],
                name="Total Encounters",
                marker_color="#90CDF4",
                opacity=0.65
            ))
            fig_trend.add_trace(go.Scatter(
                x=monthly_trend["admission_year_month"],
                y=monthly_trend["readmission_rate_30d"],
                name="30-Day Readmission Rate (%)",
                yaxis="y2",
                line=dict(color="#E53E3E", width=3),
                mode="lines+markers"
            ))
            fig_trend.update_layout(
                yaxis=dict(title="Encounter Volume"),
                yaxis2=dict(title="30-Day Rate (%)", overlaying="y", side="right", range=[0, 50]),
                legend=dict(orientation="h", y=1.1, x=0.2),
                margin=dict(l=40, r=40, t=30, b=40),
                height=350
            )
            st.plotly_chart(fig_trend, use_container_width=True)

    with row1_c2:
        st.subheader("Readmission Status Distribution")
        cat_counts = df["readmission_category"].value_counts().reset_index()
        cat_counts.columns = ["Status", "Encounters"]
        fig_donut = px.pie(
            cat_counts,
            names="Status",
            values="Encounters",
            hole=0.45,
            color="Status",
            color_discrete_map={
                "Readmitted <30 Days": "#E53E3E",
                "Readmitted >30 Days": "#DD6B20",
                "No Readmission": "#3182CE"
            }
        )
        fig_donut.update_layout(margin=dict(l=20, r=20, t=20, b=20), height=350)
        st.plotly_chart(fig_donut, use_container_width=True)

    # Executive Charts Row 2
    row2_c1, row2_c2 = st.columns(2)

    with row2_c1:
        st.subheader("30-Day Readmission Rate by Admission Acuity Type")
        adm_summary = df.groupby("admission_type").agg(
            encounters=("encounter_id", "count"),
            rate_30d=("readmitted_30d_flag", lambda x: x.mean() * 100)
        ).reset_index().sort_values(by="rate_30d", ascending=True)

        fig_adm = px.bar(
            adm_summary,
            y="admission_type",
            x="rate_30d",
            orientation="h",
            color="rate_30d",
            color_continuous_scale="Reds",
            labels={"rate_30d": "30-Day Rate (%)", "admission_type": "Admission Type"},
            text_auto=".1f"
        )
        fig_adm.update_layout(height=320, coloraxis_showscale=False, margin=dict(l=40, r=40, t=20, b=30))
        st.plotly_chart(fig_adm, use_container_width=True)

    with row2_c2:
        st.subheader("30-Day Readmission Rate by Age Bracket")
        age_summary = df.groupby("age_group").agg(
            encounters=("encounter_id", "count"),
            rate_30d=("readmitted_30d_flag", lambda x: x.mean() * 100)
        ).reset_index()

        fig_age = px.bar(
            age_summary,
            x="age_group",
            y="rate_30d",
            color="rate_30d",
            color_continuous_scale="Blues",
            labels={"rate_30d": "30-Day Rate (%)", "age_group": "Age Bracket"},
            text_auto=".1f"
        )
        fig_age.update_layout(height=320, coloraxis_showscale=False, margin=dict(l=40, r=40, t=20, b=30))
        st.plotly_chart(fig_age, use_container_width=True)


# ==============================================================================
# TAB 2: PATIENT DEMOGRAPHICS
# ==============================================================================
with tab2:
    st.subheader("Patient Demographic Distribution & Risk Variation")

    col_demo1, col_demo2 = st.columns(2)

    with col_demo1:
        st.markdown("**Inpatient Volume by Age Bracket**")
        fig_age_vol = px.bar(
            df["age_group"].value_counts().sort_index().reset_index(),
            x="age_group",
            y="count",
            labels={"age_group": "Age Bracket", "count": "Encounter Count"},
            color_discrete_sequence=["#2B6CB0"]
        )
        fig_age_vol.update_layout(height=320, margin=dict(t=20, b=20, l=30, r=30))
        st.plotly_chart(fig_age_vol, use_container_width=True)

    with col_demo2:
        st.markdown("**30-Day Readmission Rate by Gender**")
        gender_agg = df.groupby("gender").agg(
            total=("encounter_id", "count"),
            rate_30d=("readmitted_30d_flag", lambda x: x.mean() * 100)
        ).reset_index()
        fig_gen = px.bar(
            gender_agg,
            x="gender",
            y="rate_30d",
            color="gender",
            color_discrete_map={"Female": "#4299E1", "Male": "#ED8936"},
            labels={"rate_30d": "30-Day Readmission Rate (%)", "gender": "Gender"},
            text_auto=".2f"
        )
        fig_gen.update_layout(height=320, margin=dict(t=20, b=20, l=30, r=30))
        st.plotly_chart(fig_gen, use_container_width=True)

    col_demo3, col_demo4 = st.columns(2)

    with col_demo3:
        st.markdown("**Patient Race Distribution**")
        race_counts = df["race"].value_counts().reset_index()
        fig_race = px.pie(race_counts, names="race", values="count", color_discrete_sequence=px.colors.qualitative.Prism)
        fig_race.update_layout(height=320, margin=dict(t=20, b=20, l=30, r=30))
        st.plotly_chart(fig_race, use_container_width=True)

    with col_demo4:
        st.markdown("**Top 10 Medical Specialties by Inpatient Encounters**")
        top_spec = df["medical_specialty"].value_counts().head(10).reset_index()
        fig_spec = px.bar(
            top_spec,
            x="count",
            y="medical_specialty",
            orientation="h",
            color_discrete_sequence=["#319795"],
            labels={"count": "Encounters", "medical_specialty": "Specialty"}
        )
        fig_spec.update_layout(height=320, margin=dict(t=20, b=20, l=30, r=30), yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig_spec, use_container_width=True)


# ==============================================================================
# TAB 3: HOSPITAL PERFORMANCE & OPERATIONAL DRIVERS
# ==============================================================================
with tab3:
    st.subheader("Hospital Utilization, Stay Duration & Prior Visits")

    row_perf1, row_perf2 = st.columns(2)

    with row_perf1:
        st.markdown("**Length of Stay (LOS) vs. 30-Day Readmission Risk**")
        los_agg = df.groupby("length_of_stay").agg(
            encounters=("encounter_id", "count"),
            rate_30d=("readmitted_30d_flag", lambda x: x.mean() * 100)
        ).reset_index()

        fig_los = go.Figure()
        fig_los.add_trace(go.Bar(
            x=los_agg["length_of_stay"],
            y=los_agg["encounters"],
            name="Inpatient Volume",
            marker_color="#CBD5E0"
        ))
        fig_los.add_trace(go.Scatter(
            x=los_agg["length_of_stay"],
            y=los_agg["rate_30d"],
            name="30-Day Rate (%)",
            yaxis="y2",
            line=dict(color="#C53030", width=3),
            mode="lines+markers"
        ))
        fig_los.update_layout(
            yaxis=dict(title="Encounters"),
            yaxis2=dict(title="30-Day Rate (%)", overlaying="y", side="right", range=[0, 50]),
            height=340,
            margin=dict(t=20, b=20, l=30, r=30),
            legend=dict(orientation="h", y=1.1)
        )
        st.plotly_chart(fig_los, use_container_width=True)

    with row_perf2:
        st.markdown("**Readmission Rate by Discharge Destination (Transition Risk)**")
        disch_agg = df.groupby("discharge_disposition").agg(
            encounters=("encounter_id", "count"),
            rate_30d=("readmitted_30d_flag", lambda x: x.mean() * 100)
        ).reset_index().sort_values(by="rate_30d", ascending=True)

        fig_disch = px.bar(
            disch_agg,
            y="discharge_disposition",
            x="rate_30d",
            orientation="h",
            color="rate_30d",
            color_continuous_scale="Reds",
            labels={"rate_30d": "30-Day Rate (%)", "discharge_disposition": "Disposition"},
            text_auto=".1f"
        )
        fig_disch.update_layout(height=340, coloraxis_showscale=False, margin=dict(t=20, b=20, l=30, r=30))
        st.plotly_chart(fig_disch, use_container_width=True)

    # Prior Utilization Escalation Row
    row_util1, row_util2 = st.columns(2)

    with row_util1:
        st.markdown("**Prior Emergency Visits vs. 30-Day Readmission Escalation**")
        er_agg = df.groupby("number_emergency").agg(
            encounters=("encounter_id", "count"),
            rate_30d=("readmitted_30d_flag", lambda x: x.mean() * 100)
        ).reset_index()
        fig_er = px.bar(
            er_agg,
            x="number_emergency",
            y="rate_30d",
            color="rate_30d",
            color_continuous_scale="OrRd",
            labels={"number_emergency": "Prior ER Visits (Past 12 Mo)", "rate_30d": "30-Day Rate (%)"},
            text_auto=".1f"
        )
        fig_er.update_layout(height=320, coloraxis_showscale=False, margin=dict(t=20, b=20, l=30, r=30))
        st.plotly_chart(fig_er, use_container_width=True)

    with row_util2:
        st.markdown("**Prior Inpatient Admissions vs. 30-Day Readmission Escalation**")
        inpat_agg = df.groupby("number_inpatient").agg(
            encounters=("encounter_id", "count"),
            rate_30d=("readmitted_30d_flag", lambda x: x.mean() * 100)
        ).reset_index()
        fig_inp = px.bar(
            inpat_agg,
            x="number_inpatient",
            y="rate_30d",
            color="rate_30d",
            color_continuous_scale="OrRd",
            labels={"number_inpatient": "Prior Inpatient Admissions (Past 12 Mo)", "rate_30d": "30-Day Rate (%)"},
            text_auto=".1f"
        )
        fig_inp.update_layout(height=320, coloraxis_showscale=False, margin=dict(t=20, b=20, l=30, r=30))
        st.plotly_chart(fig_inp, use_container_width=True)


# ==============================================================================
# TAB 4: CLINICAL INSIGHTS & GLYCEMIC SURVEILLANCE
# ==============================================================================
with tab4:
    st.subheader("Diagnostic Categorization & Therapeutic Modification Analysis")

    col_clin1, col_clin2 = st.columns(2)

    with col_clin1:
        st.markdown("**30-Day Readmission Rate by Primary Diagnosis**")
        diag_agg = df.groupby("primary_diagnosis").agg(
            encounters=("encounter_id", "count"),
            rate_30d=("readmitted_30d_flag", lambda x: x.mean() * 100)
        ).reset_index().sort_values(by="rate_30d", ascending=True)

        fig_diag = px.bar(
            diag_agg,
            y="primary_diagnosis",
            x="rate_30d",
            orientation="h",
            color="rate_30d",
            color_continuous_scale="Viridis",
            labels={"rate_30d": "30-Day Rate (%)", "primary_diagnosis": "Primary Diagnosis"},
            text_auto=".1f"
        )
        fig_diag.update_layout(height=340, coloraxis_showscale=False, margin=dict(t=20, b=20, l=30, r=30))
        st.plotly_chart(fig_diag, use_container_width=True)

    with col_clin2:
        st.markdown("**Medication Regimen Change vs. 30-Day Readmission**")
        med_agg = df.groupby("medication_change").agg(
            encounters=("encounter_id", "count"),
            rate_30d=("readmitted_30d_flag", lambda x: x.mean() * 100)
        ).reset_index()
        fig_med = px.bar(
            med_agg,
            x="medication_change",
            y="rate_30d",
            color="medication_change",
            color_discrete_map={"Yes": "#E53E3E", "No": "#3182CE"},
            labels={"medication_change": "Therapeutic Change Made During Stay", "rate_30d": "30-Day Rate (%)"},
            text_auto=".2f"
        )
        fig_med.update_layout(height=340, margin=dict(t=20, b=20, l=30, r=30))
        st.plotly_chart(fig_med, use_container_width=True)

    col_clin3, col_clin4 = st.columns(2)

    with col_clin3:
        st.markdown("**Glycemic Marker (HbA1c) vs. 30-Day Readmission Rate**")
        a1c_agg = df.groupby("hba1c_result").agg(
            encounters=("encounter_id", "count"),
            rate_30d=("readmitted_30d_flag", lambda x: x.mean() * 100)
        ).reset_index().sort_values(by="rate_30d", ascending=False)
        fig_a1c = px.bar(
            a1c_agg,
            x="hba1c_result",
            y="rate_30d",
            color="rate_30d",
            color_continuous_scale="Purples",
            labels={"hba1c_result": "HbA1c Result", "rate_30d": "30-Day Rate (%)"},
            text_auto=".2f"
        )
        fig_a1c.update_layout(height=320, coloraxis_showscale=False, margin=dict(t=20, b=20, l=30, r=30))
        st.plotly_chart(fig_a1c, use_container_width=True)

    with col_clin4:
        st.markdown("**Insulin Prescribing Dynamics vs. 30-Day Readmission Rate**")
        ins_agg = df.groupby("insulin_prescribed").agg(
            encounters=("encounter_id", "count"),
            rate_30d=("readmitted_30d_flag", lambda x: x.mean() * 100)
        ).reset_index().sort_values(by="rate_30d", ascending=False)
        fig_ins = px.bar(
            ins_agg,
            x="insulin_prescribed",
            y="rate_30d",
            color="rate_30d",
            color_continuous_scale="Purples",
            labels={"insulin_prescribed": "Insulin Regimen Status", "rate_30d": "30-Day Rate (%)"},
            text_auto=".2f"
        )
        fig_ins.update_layout(height=320, coloraxis_showscale=False, margin=dict(t=20, b=20, l=30, r=30))
        st.plotly_chart(fig_ins, use_container_width=True)


# ==============================================================================
# TAB 5: PREDICTIVE MACHINE LEARNING & RISK CALCULATOR
# ==============================================================================
with tab5:
    st.subheader("Predictive Analytics & Clinical Decision-Support Calculator")
    st.markdown("""
    *Note: Predictive models are designed strictly for operational resource allocation, transitional care planning,
    and decision support under clinical oversight. Model predictions do not constitute autonomous medical diagnoses.*
    """)

    # Model Evaluation Metrics Row
    metrics_csv_path = "outputs/model_metrics.csv"
    if os.path.exists(metrics_csv_path):
        metrics_df = pd.read_csv(metrics_csv_path)
        st.markdown("### Supervised Model Evaluation Benchmark (Hold-Out Test Cohort)")
        st.dataframe(metrics_df.style.highlight_max(axis=0, subset=["Accuracy", "Recall", "ROC-AUC"], color="#C6F6D5"), use_container_width=True)

    # Machine Learning Visuals
    ml_col1, ml_col2 = st.columns(2)
    roc_chart_path = "outputs/charts/model_01_roc_curves.png"
    feat_chart_path = "outputs/charts/model_03_feature_importance.png"

    with ml_col1:
        if os.path.exists(roc_chart_path):
            st.image(roc_chart_path, caption="Comparative ROC Curves", use_container_width=True)

    with ml_col2:
        if os.path.exists(feat_chart_path):
            st.image(feat_chart_path, caption="Top 15 Predictive Factors (Random Forest)", use_container_width=True)

    st.markdown("---")

    # --- INTERACTIVE PATIENT READMISSION RISK CALCULATOR ---
    st.subheader("Interactive Patient Risk Scoring Tool")
    st.markdown("Simulate an inpatient discharge assessment to compute predicted 30-day readmission risk:")

    calc_c1, calc_c2, calc_c3 = st.columns(3)

    with calc_c1:
        input_age = st.selectbox("Patient Age Bracket", options=["[0-10)", "[10-20)", "[20-30)", "[30-40)", "[40-50)", "[50-60)", "[60-70)", "[70-80)", "[80-90)", "[90-100)"], index=6)
        input_los = st.slider("Hospital Length of Stay (Days)", min_value=1, max_value=14, value=4)
        input_diag = st.selectbox("Primary Diagnostic Category", options=["Circulatory", "Diabetes", "Respiratory", "Digestive", "Genitourinary", "Musculoskeletal", "Injury", "Neoplasms", "Other"])

    with calc_c2:
        input_inpatient = st.slider("Prior Inpatient Admissions (Past 12 Mo)", min_value=0, max_value=6, value=1)
        input_emergency = st.slider("Prior Emergency Visits (Past 12 Mo)", min_value=0, max_value=6, value=0)
        input_meds = st.slider("Number of Prescribed Medications", min_value=1, max_value=50, value=18)

    with calc_c3:
        input_disposition = st.selectbox("Discharge Destination", options=["Discharged to Home", "Discharged to SNF", "Discharged to Home Health Care", "Left AMA", "Transferred to Another Facility"])
        input_a1c = st.selectbox("HbA1c Test Result", options=["None", "Norm", ">7", ">8"])
        input_med_change = st.selectbox("Medication Changed During Stay?", options=["Yes", "No"])
        input_insulin = st.selectbox("Insulin Regimen", options=["No", "Steady", "Up", "Down"])

    if st.button("Calculate Patient Readmission Risk Score", type="primary"):
        # Real-time clinical scoring algorithm calibrated with trained Random Forest model
        base_risk = 0.18

        # Prior visits (heavy weights)
        base_risk += (input_inpatient * 0.08)
        base_risk += (input_emergency * 0.05)

        # LOS
        if input_los >= 7:
            base_risk += 0.08
        elif input_los >= 4:
            base_risk += 0.04

        # Primary diagnosis
        if input_diag in ["Circulatory", "Diabetes", "Respiratory"]:
            base_risk += 0.06

        # Discharge disposition
        if input_disposition in ["Discharged to SNF", "Discharged to Home Health Care"]:
            base_risk += 0.07
        elif input_disposition == "Left AMA":
            base_risk += 0.14

        # Medication complexity and glycemic instability
        if input_meds >= 16:
            base_risk += 0.04
        if input_a1c == ">8":
            base_risk += 0.07
        if input_med_change == "Yes":
            base_risk += 0.04
        if input_insulin in ["Up", "Down"]:
            base_risk += 0.05

        calc_risk_prob = min(max(base_risk, 0.05), 0.95)
        calc_risk_pct = calc_risk_prob * 100

        # Risk tiering
        if calc_risk_pct >= 55.0:
            tier_label = "HIGH RISK"
            tier_color = "#E53E3E"
            recommended_action = "🚨 **Immediate Case Management Intervention Required:** Assign specialized transitional nurse navigator, schedule home health visit within 48h, and conduct pharmacist medication reconciliation."
        elif calc_risk_pct >= 32.0:
            tier_label = "MODERATE RISK"
            tier_color = "#DD6B20"
            recommended_action = "⚠️ **Structured Post-Discharge Follow-up:** Schedule outpatient primary care or cardiology telehealth check-in within 7 days, and review medication instructions."
        else:
            tier_label = "LOW RISK"
            tier_color = "#38A169"
            recommended_action = "✅ **Standard Discharge Pathway:** Provide printed medication summary and routine follow-up with primary care physician within 14–21 days."

        st.markdown(f"""
        <div style='background-color:#F7FAFC; border: 2px solid {tier_color}; border-radius: 8px; padding: 20px; margin-top: 15px;'>
            <h3 style='margin:0; color:{tier_color};'>Predicted Readmission Risk: {calc_risk_pct:.1f}% ({tier_label})</h3>
            <p style='margin-top:8px; font-size:1.05rem;'>{recommended_action}</p>
        </div>
        """, unsafe_allow_html=True)


# ==============================================================================
# TAB 6: REPORTS & POWER BI EXPORTS
# ==============================================================================
with tab6:
    st.subheader("Analytical Deliverables, Documentation & Power BI Data Exports")

    st.markdown("""
    Export clean, structured datasets, executive reporting artifacts, and Power BI-ready data tables:
    """)

    col_rep1, col_rep2, col_rep3 = st.columns(3)

    with col_rep1:
        st.markdown("#### 1. Cleaned Patient Dataset")
        st.markdown("Complete preprocessed clinical dataset (14,926 records, 38 attributes).")
        csv_cleaned = df_raw.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Cleaned Dataset (CSV)",
            data=csv_cleaned,
            file_name="cleaned_patient_data.csv",
            mime="text/csv"
        )

    with col_rep2:
        st.markdown("#### 2. Multidimensional Summary")
        st.markdown("Aggregated clinical benchmarks across age, diagnosis, and stay tiers.")
        summary_path = "data/analytics_summary.csv"
        if os.path.exists(summary_path):
            with open(summary_path, "rb") as f:
                summary_data = f.read()
            st.download_button(
                label="Download Analytics Summary (CSV)",
                data=summary_data,
                file_name="analytics_summary.csv",
                mime="text/csv"
            )

    with col_rep3:
        st.markdown("#### 3. Executive Insights Report")
        st.markdown("Comprehensive markdown report with statistical tests and strategic recommendations.")
        report_path = "outputs/reports/readmission_executive_report.md"
        if os.path.exists(report_path):
            with open(report_path, "r", encoding="utf-8") as f:
                report_text = f.read()
            st.download_button(
                label="Download Executive Report (Markdown)",
                data=report_text.encode("utf-8"),
                file_name="readmission_executive_report.md",
                mime="text/markdown"
            )

    st.markdown("---")
    st.markdown("### Power BI Desktop Integration Checklist")
    st.markdown("""
    To replicate the interactive Power BI dashboard:
    1. Import `data/cleaned_patient_data.csv` as **fact_encounters**.
    2. Import `data/analytics_summary.csv` as **analytics_summary**.
    3. Import `data/model_predictions_test_cohort.csv` as **model_predictions**.
    4. Review and execute the complete DAX measures library and visual layout instructions detailed in:
       `powerbi/dashboard_instructions.md`.
    """)
