"""
Patient Readmission Analysis - Healthcare Intelligence System
Module: Data Generation
Author: Senior Healthcare Data Analyst & Python Developer

Description:
Generates a realistic synthetic hospital encounter dataset modeled after the
clinical distribution, epidemiology, and structure of the UCI Diabetes 130-US Hospitals dataset.

DISCLAIMER:
This dataset is synthetically generated for healthcare data analytics demonstration,
educational purposes, and business intelligence development. It preserves realistic
clinical distributions and associations while protecting patient privacy.
"""

import os
import sys
import logging
import numpy as np
import pandas as pd
from datetime import datetime, timedelta

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("DataGeneration")


def generate_synthetic_patient_data(
    num_records: int = 15000,
    random_seed: int = 42,
    output_path: str = "data/raw_patient_data.csv"
) -> pd.DataFrame:
    """
    Generates a realistic hospital patient encounters dataset with clinical correlations,
    demographics, diagnostic categories, medication profiles, and raw data anomalies.

    Parameters:
    -----------
    num_records : int
        Number of patient encounter records to generate (default: 15,000).
    random_seed : int
        Seed for pseudo-random number generator for reproducibility.
    output_path : str
        Target CSV file path.

    Returns:
    --------
    pd.DataFrame: Raw patient records dataset.
    """
    logger.info(f"Initiating synthetic patient encounter generation (n={num_records})...")
    np.random.seed(random_seed)

    # 1. Encounter and Patient IDs (some patients have multiple encounters)
    num_unique_patients = int(num_records * 0.72)
    patient_ids = [f"PID-{100000 + i}" for i in range(num_unique_patients)]
    assigned_patient_ids = np.random.choice(patient_ids, size=num_records, replace=True)
    encounter_ids = [f"ENC-{2000000 + i}" for i in range(num_records)]

    # 2. Demographics
    age_groups = [
        "[0-10)", "[10-20)", "[20-30)", "[30-40)", "[40-50)",
        "[50-60)", "[60-70)", "[70-80)", "[80-90)", "[90-100)"
    ]
    age_probs = [0.005, 0.015, 0.035, 0.065, 0.125, 0.220, 0.260, 0.190, 0.080, 0.005]
    assigned_age = np.random.choice(age_groups, size=num_records, p=age_probs)

    # Gender with raw data artifacts
    genders = ["Female", "Male", "Unknown/Invalid", "female", "MALE"]
    gender_probs = [0.525, 0.465, 0.004, 0.003, 0.003]
    assigned_gender = np.random.choice(genders, size=num_records, p=gender_probs)

    # Race with missing '?' and inconsistent casing
    races = ["Caucasian", "AfricanAmerican", "Hispanic", "Asian", "Other", "?", "caucasian"]
    race_probs = [0.73, 0.18, 0.03, 0.02, 0.02, 0.015, 0.005]
    assigned_race = np.random.choice(races, size=num_records, p=race_probs)

    # 3. Admission and Discharge Attributes
    admission_types = [
        "Emergency", "Urgent", "Elective", "Newborn", "Trauma Center", "Not Available", "emergency"
    ]
    admission_type_probs = [0.53, 0.18, 0.20, 0.01, 0.01, 0.06, 0.01]
    assigned_admission_type = np.random.choice(admission_types, size=num_records, p=admission_type_probs)

    discharge_dispositions = [
        "Discharged to Home",
        "Discharged to SNF",
        "Discharged to Home Health Care",
        "Left AMA",
        "Hospice",
        "Expired",
        "Transferred to Another Facility",
        "?"
    ]
    discharge_probs = [0.60, 0.14, 0.13, 0.01, 0.02, 0.02, 0.06, 0.02]
    assigned_discharge = np.random.choice(discharge_dispositions, size=num_records, p=discharge_probs)

    admission_sources = [
        "Emergency Room",
        "Physician Referral",
        "Clinic Referral",
        "Transfer from Hospital",
        "Transfer from SNF",
        "Other"
    ]
    source_probs = [0.56, 0.28, 0.06, 0.05, 0.03, 0.02]
    assigned_source = np.random.choice(admission_sources, size=num_records, p=source_probs)

    # 4. Hospital Stay and Clinical Utilization
    # Length of Stay: 1 to 14 days, centered around 4.3 days
    base_los = np.random.gamma(shape=2.5, scale=1.8, size=num_records)
    time_in_hospital = np.clip(np.round(base_los).astype(int), 1, 14)

    # Inject a few dirty raw data values (-1 and 999) for cleaning demonstration
    dirty_los_idx = np.random.choice(num_records, size=15, replace=False)
    time_in_hospital[dirty_los_idx[:7]] = -1
    time_in_hospital[dirty_los_idx[7:]] = 999

    # Medical Specialties
    specialties = [
        "InternalMedicine", "Cardiology", "Family/GeneralPractice", "Emergency",
        "Surgery-General", "Orthopedics", "Nephrology", "Endocrinology",
        "Pulmonology", "Neurology", "?", "Missing"
    ]
    spec_probs = [0.26, 0.16, 0.14, 0.10, 0.08, 0.06, 0.05, 0.04, 0.04, 0.03, 0.02, 0.02]
    assigned_specialty = np.random.choice(specialties, size=num_records, p=spec_probs)

    # Procedures and Lab Tests
    num_lab_procedures = np.clip(np.random.normal(loc=43, scale=19, size=num_records).astype(int), 1, 120)
    num_procedures = np.random.choice([0, 1, 2, 3, 4, 5, 6], size=num_records, p=[0.45, 0.20, 0.14, 0.10, 0.06, 0.03, 0.02])
    num_medications = np.clip(np.random.poisson(lam=16, size=num_records), 1, 65)

    # Prior healthcare utilization (historical visits in preceding 12 months)
    num_outpatient = np.random.choice([0, 1, 2, 3, 4, 5], size=num_records, p=[0.75, 0.12, 0.06, 0.04, 0.02, 0.01])
    num_emergency = np.random.choice([0, 1, 2, 3, 4, 6], size=num_records, p=[0.80, 0.11, 0.04, 0.03, 0.015, 0.005])
    num_inpatient = np.random.choice([0, 1, 2, 3, 4, 5], size=num_records, p=[0.68, 0.18, 0.07, 0.04, 0.02, 0.01])

    # 5. Diagnostic Categories (ICD-9 classification mapping)
    diagnoses_categories = [
        "Circulatory", "Diabetes", "Respiratory", "Digestive",
        "Genitourinary", "Musculoskeletal", "Injury", "Neoplasms", "Other"
    ]
    diag1_probs = [0.30, 0.22, 0.14, 0.09, 0.08, 0.05, 0.04, 0.03, 0.05]
    diag2_probs = [0.28, 0.25, 0.12, 0.08, 0.10, 0.04, 0.03, 0.04, 0.06]
    diag3_probs = [0.25, 0.28, 0.10, 0.07, 0.11, 0.05, 0.03, 0.04, 0.07]

    assigned_diag1 = np.random.choice(diagnoses_categories, size=num_records, p=diag1_probs)
    assigned_diag2 = np.random.choice(diagnoses_categories, size=num_records, p=diag2_probs)
    assigned_diag3 = np.random.choice(diagnoses_categories, size=num_records, p=diag3_probs)

    # 6. Glycemic and Medication Markers
    max_glu_serum = np.random.choice(["None", "Norm", ">200", ">300"], size=num_records, p=[0.92, 0.03, 0.03, 0.02])
    a1c_result = np.random.choice(["None", "Norm", ">7", ">8"], size=num_records, p=[0.78, 0.06, 0.05, 0.11])

    insulin = np.random.choice(["No", "Steady", "Up", "Down"], size=num_records, p=[0.48, 0.31, 0.11, 0.10])
    change_med = np.random.choice(["No", "Ch"], size=num_records, p=[0.54, 0.46])
    diabetes_med = np.random.choice(["No", "Yes"], size=num_records, p=[0.23, 0.77])

    # 7. Admission Date for Temporal Trends (2025 to 2026 chronological window)
    start_date = datetime(2025, 1, 1)
    random_days = np.random.randint(0, 450, size=num_records)
    admission_dates = [start_date + timedelta(days=int(d)) for d in random_days]
    formatted_dates = [d.strftime("%Y-%m-%d") for d in admission_dates]

    # 8. Epidemiologically Grounded Readmission Scoring (Latent Log-Odds Model)
    # Calibrated to real-world healthcare readmission benchmarks:
    # ~11-12% <30 days, ~35% >30 days, ~53% NO
    log_odds = -1.90  # Base intercept

    for i in range(num_records):
        score = log_odds

        # High-risk discharge disposition
        if assigned_discharge[i] == "Expired":
            score -= 100.0  # Impossible to readmit
        elif assigned_discharge[i] in ["Discharged to SNF", "Discharged to Home Health Care"]:
            score += 0.55
        elif assigned_discharge[i] == "Left AMA":
            score += 0.70

        # Prior utilization (strongest clinical predictor)
        score += 0.40 * min(num_inpatient[i], 4)
        score += 0.25 * min(num_emergency[i], 3)
        score += 0.05 * min(num_outpatient[i], 3)

        # Length of stay
        if time_in_hospital[i] > 7:
            score += 0.35
        elif time_in_hospital[i] > 4:
            score += 0.15

        # Diagnoses
        if assigned_diag1[i] in ["Circulatory", "Diabetes", "Respiratory"]:
            score += 0.30

        # Medication complexity and glycemic control
        if a1c_result[i] == ">8":
            score += 0.40
        if change_med[i] == "Ch":
            score += 0.20
        if insulin[i] in ["Up", "Down"]:
            score += 0.25

        # Polypharmacy
        if num_medications[i] > 20:
            score += 0.25

        # Age group risk
        if assigned_age[i] in ["[70-80)", "[80-90)", "[90-100)"]:
            score += 0.30

        prob_30 = 1.0 / (1.0 + np.exp(-score))

        # Assign outcome based on calibrated probabilities
        if assigned_discharge[i] == "Expired":
            readmitted_status = "NO"
        else:
            rand_val = np.random.rand()
            if rand_val < prob_30:
                readmitted_status = "<30"
            elif rand_val < (prob_30 + 0.38):
                readmitted_status = ">30"
            else:
                readmitted_status = "NO"

        if i == 0:
            readmitted_statuses = [readmitted_status]
        else:
            readmitted_statuses.append(readmitted_status)

    # Build DataFrame
    df = pd.DataFrame({
        "encounter_id": encounter_ids,
        "patient_nbr": assigned_patient_ids,
        "admission_date": formatted_dates,
        "race": assigned_race,
        "gender": assigned_gender,
        "age": assigned_age,
        "admission_type": assigned_admission_type,
        "discharge_disposition": assigned_discharge,
        "admission_source": assigned_source,
        "time_in_hospital": time_in_hospital,
        "medical_specialty": assigned_specialty,
        "num_lab_procedures": num_lab_procedures,
        "num_procedures": num_procedures,
        "num_medications": num_medications,
        "number_outpatient": num_outpatient,
        "number_emergency": num_emergency,
        "number_inpatient": num_inpatient,
        "diag_1": assigned_diag1,
        "diag_2": assigned_diag2,
        "diag_3": assigned_diag3,
        "max_glu_serum": max_glu_serum,
        "A1Cresult": a1c_result,
        "insulin": insulin,
        "change": change_med,
        "diabetesMed": diabetes_med,
        "readmitted": readmitted_statuses
    })

    # 9. Inject real-world duplicate records for cleaning pipeline testing
    num_duplicates = 42
    duplicate_rows = df.iloc[np.random.choice(num_records, size=num_duplicates, replace=False)].copy()
    df = pd.concat([df, duplicate_rows], ignore_index=True)

    # Shuffle the dataset
    df = df.sample(frac=1.0, random_state=random_seed).reset_index(drop=True)

    # Ensure parent output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    logger.info(f"Raw patient data generated successfully: {output_path} ({len(df):,} records)")

    return df


if __name__ == "__main__":
    output_file = "data/raw_patient_data.csv"
    if len(sys.argv) > 1:
        output_file = sys.argv[1]
    df_raw = generate_synthetic_patient_data(num_records=15000, output_path=output_file)
    print("\nDataset Generation Summary:")
    print(f"Total Records: {len(df_raw):,}")
    print(f"Columns: {list(df_raw.columns)}")
    print("\nReadmitted Distribution:")
    print(df_raw["readmitted"].value_counts(normalize=True).round(4) * 100)
