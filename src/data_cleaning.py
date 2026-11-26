"""
Patient Readmission Analysis - Healthcare Intelligence System
Module: Data Cleaning & Preprocessing Pipeline
Author: Senior Healthcare Data Analyst & Python Developer

Description:
Performs enterprise-grade data cleaning, validation, type conversions,
outlier auditing, and feature creation on raw hospital encounter data.
Outputs standardized, production-ready dataset for exploratory analytics,
Power BI data modeling, and machine learning models.
"""

import os
import sys
import logging
import numpy as np
import pandas as pd
from typing import Tuple, Dict, Any

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("DataCleaning")


class HealthcareDataCleaner:
    """
    Enterprise data cleaning pipeline tailored for healthcare encounter records.
    Handles data quality anomalies, medical coding discrepancies, and clinical derivations.
    """

    def __init__(self, raw_data_path: str = "data/raw_patient_data.csv"):
        self.raw_data_path = raw_data_path
        self.df: pd.DataFrame = pd.DataFrame()
        self.cleaning_audit_log: Dict[str, Any] = {}

    def load_data(self) -> pd.DataFrame:
        """Loads the raw patient encounter dataset."""
        if not os.path.exists(self.raw_data_path):
            raise FileNotFoundError(f"Raw data file not found at: {self.raw_data_path}")
        logger.info(f"Loading raw dataset from {self.raw_data_path}...")
        self.df = pd.read_csv(self.raw_data_path)
        self.cleaning_audit_log["initial_row_count"] = len(self.df)
        self.cleaning_audit_log["initial_column_count"] = len(self.df.columns)
        logger.info(f"Loaded {len(self.df):,} rows and {len(self.df.columns)} columns.")
        return self.df

    def remove_duplicates(self) -> None:
        """Identifies and purges duplicate encounter records."""
        initial_len = len(self.df)
        # Check duplicates on encounter_id or full duplicate rows
        duplicates_count = self.df.duplicated(subset=["encounter_id"]).sum()
        self.df = self.df.drop_duplicates(subset=["encounter_id"], keep="first").reset_index(drop=True)
        self.cleaning_audit_log["duplicates_removed"] = int(duplicates_count)
        logger.info(f"Removed {duplicates_count:,} duplicate encounter records (rows remaining: {len(self.df):,}).")

    def standardize_column_names(self) -> None:
        """Standardizes column names into consistent healthcare industry snake_case naming."""
        column_mapping = {
            "patient_nbr": "patient_id",
            "encounter_id": "encounter_id",
            "admission_date": "admission_date",
            "race": "race",
            "gender": "gender",
            "age": "age_group",
            "admission_type": "admission_type",
            "discharge_disposition": "discharge_disposition",
            "admission_source": "admission_source",
            "time_in_hospital": "length_of_stay",
            "medical_specialty": "medical_specialty",
            "num_lab_procedures": "num_lab_procedures",
            "num_procedures": "num_procedures",
            "num_medications": "num_medications",
            "number_outpatient": "number_outpatient",
            "number_emergency": "number_emergency",
            "number_inpatient": "number_inpatient",
            "diag_1": "primary_diagnosis",
            "diag_2": "secondary_diagnosis",
            "diag_3": "additional_diagnosis",
            "max_glu_serum": "glucose_test_result",
            "A1Cresult": "hba1c_result",
            "insulin": "insulin_prescribed",
            "change": "medication_change",
            "diabetesMed": "diabetes_medication",
            "readmitted": "readmission_status"
        }
        self.df = self.df.rename(columns=column_mapping)
        logger.info("Column names successfully mapped and standardized.")

    def handle_invalid_and_missing_values(self) -> None:
        """
        Cleans placeholder tokens ('?', 'None', 'Unknown'), standardizes casing,
        corrects invalid biological or stay values, and handles clinical nulls.
        """
        logger.info("Handling missing and anomalous values...")

        # 1. Clean categorical inconsistencies and unknown tokens
        # Standardize gender
        self.df["gender"] = self.df["gender"].astype(str).str.strip().str.capitalize()
        # Drop or impute invalid genders
        invalid_genders = self.df[~self.df["gender"].isin(["Female", "Male"])].index
        self.cleaning_audit_log["invalid_gender_records"] = len(invalid_genders)
        self.df = self.df.drop(index=invalid_genders).reset_index(drop=True)

        # Standardize race: replace '?', 'Unknown', or lowercased variants
        self.df["race"] = self.df["race"].astype(str).str.strip()
        race_clean_map = {
            "?": "Other/Unknown",
            "Unknown": "Other/Unknown",
            "caucasian": "Caucasian",
            "nan": "Other/Unknown"
        }
        self.df["race"] = self.df["race"].replace(race_clean_map)
        self.df["race"] = self.df["race"].apply(lambda x: "Other/Unknown" if x not in [
            "Caucasian", "AfricanAmerican", "Hispanic", "Asian", "Other"
        ] else x)

        # Standardize admission type
        self.df["admission_type"] = self.df["admission_type"].astype(str).str.strip().str.title()
        self.df["admission_type"] = self.df["admission_type"].replace({"Emergency": "Emergency", "Not Available": "Other/Unspecified"})

        # Standardize medical specialty
        self.df["medical_specialty"] = self.df["medical_specialty"].astype(str).str.strip()
        self.df["medical_specialty"] = self.df["medical_specialty"].replace({
            "?": "Unspecified",
            "Missing": "Unspecified",
            "nan": "Unspecified"
        })

        # Standardize discharge disposition
        self.df["discharge_disposition"] = self.df["discharge_disposition"].astype(str).str.strip()
        self.df["discharge_disposition"] = self.df["discharge_disposition"].replace({
            "?": "Other/Unknown",
            "nan": "Other/Unknown"
        })

        # Standardize medication change: 'Ch' -> 'Yes', 'No' -> 'No'
        self.df["medication_change"] = self.df["medication_change"].replace({"Ch": "Yes", "No": "No"})

        # 2. Correct clinical stay anomalies (Length of stay)
        # Drop or fix negative or extreme corrupted numbers
        invalid_los = self.df[(self.df["length_of_stay"] <= 0) | (self.df["length_of_stay"] > 30)].index
        self.cleaning_audit_log["invalid_length_of_stay_records"] = len(invalid_los)
        # Impute with median length of stay
        median_los = int(self.df["length_of_stay"].median())
        self.df.loc[invalid_los, "length_of_stay"] = median_los

        # 3. Clinical consistency rule:
        # Patients who Expired (passed away in hospital) cannot be readmitted
        expired_mask = self.df["discharge_disposition"] == "Expired"
        self.df.loc[expired_mask, "readmission_status"] = "NO"

        logger.info("Missing value imputation and data consistency validation completed.")

    def enforce_data_types(self) -> None:
        """Enforces rigorous pandas data types for downstream numerical computation and BI ingestion."""
        logger.info("Enforcing explicit data types...")
        # Parse admission date
        if "admission_date" in self.df.columns:
            self.df["admission_date"] = pd.to_datetime(self.df["admission_date"], errors="coerce")

        int_cols = [
            "length_of_stay", "num_lab_procedures", "num_procedures", "num_medications",
            "number_outpatient", "number_emergency", "number_inpatient"
        ]
        for col in int_cols:
            self.df[col] = pd.to_numeric(self.df[col], errors="coerce").fillna(0).astype(int)

        str_cols = [
            "encounter_id", "patient_id", "race", "gender", "age_group", "admission_type",
            "discharge_disposition", "admission_source", "medical_specialty",
            "primary_diagnosis", "secondary_diagnosis", "additional_diagnosis",
            "glucose_test_result", "hba1c_result", "insulin_prescribed",
            "medication_change", "diabetes_medication", "readmission_status"
        ]
        for col in str_cols:
            self.df[col] = self.df[col].astype(str)

    def engineer_calculated_columns(self) -> None:
        """
        Creates calculated business & clinical indicator columns:
        - 30-Day Readmission Binary Flag (Industry CMS standard)
        - Readmission 3-Class Categorical Description
        - Total Prior Healthcare Encounters
        - High Healthcare Utilizer Indicator
        - Polypharmacy Indicator
        - Length of Stay Tier
        - Approximate Age Midpoint
        - Glycemic Assessment Profile
        """
        logger.info("Generating calculated and derived clinical feature columns...")

        # 1. 30-day Readmission Binary Target (1 = readmitted < 30 days, 0 = otherwise)
        self.df["readmitted_30d_flag"] = (self.df["readmission_status"] == "<30").astype(int)

        # 2. Overall Readmission Binary Flag (1 = readmitted any time, 0 = NO)
        self.df["readmitted_overall_flag"] = (self.df["readmission_status"] != "NO").astype(int)

        # 3. Formatted Readmission Category
        status_map = {
            "<30": "Readmitted <30 Days",
            ">30": "Readmitted >30 Days",
            "NO": "No Readmission"
        }
        self.df["readmission_category"] = self.df["readmission_status"].map(status_map).fillna("No Readmission")

        # 4. Total Prior Healthcare Encounters (Utilization index)
        self.df["total_prior_visits"] = (
            self.df["number_outpatient"] + self.df["number_emergency"] + self.df["number_inpatient"]
        )

        # 5. High Utilizer Indicator (>= 3 historical encounters in preceding 12 mo)
        self.df["high_utilizer_flag"] = (self.df["total_prior_visits"] >= 3).astype(int)

        # 6. Prior Emergency Visit Flag
        self.df["has_prior_emergency"] = (self.df["number_emergency"] > 0).astype(int)

        # 7. Prior Inpatient Admission Flag
        self.df["has_prior_inpatient"] = (self.df["number_inpatient"] > 0).astype(int)

        # 8. Polypharmacy Flag (>= 16 concurrent medications)
        self.df["polypharmacy_flag"] = (self.df["num_medications"] >= 16).astype(int)

        # 9. Length of Stay Categorical Bins
        def categorize_los(days: int) -> str:
            if days <= 2:
                return "1-2 Days (Short)"
            elif days <= 5:
                return "3-5 Days (Moderate)"
            elif days <= 8:
                return "6-8 Days (Extended)"
            else:
                return "9+ Days (Long Stay)"

        self.df["los_category"] = self.df["length_of_stay"].apply(categorize_los)

        # 10. Age numeric midpoint approximation for regression & correlation
        age_midpoints = {
            "[0-10)": 5, "[10-20)": 15, "[20-30)": 25, "[30-40)": 35, "[40-50)": 45,
            "[50-60)": 55, "[60-70)": 65, "[70-80)": 75, "[80-90)": 85, "[90-100)": 95
        }
        self.df["age_midpoint"] = self.df["age_group"].map(age_midpoints).fillna(65).astype(int)

        # 11. Glycemic Control Status
        def categorize_glycemic(a1c: str) -> str:
            if a1c == ">8":
                return "Poor Control (A1C > 8%)"
            elif a1c == ">7":
                return "Suboptimal (A1C > 7%)"
            elif a1c == "Norm":
                return "Normal Glycemia"
            else:
                return "Not Tested"

        self.df["glycemic_control_status"] = self.df["hba1c_result"].apply(categorize_glycemic)

        # 12. Admission Year-Month for temporal trend charts
        if "admission_date" in self.df.columns and pd.api.types.is_datetime64_any_dtype(self.df["admission_date"]):
            self.df["admission_year_month"] = self.df["admission_date"].dt.to_period("M").astype(str)
        else:
            self.df["admission_year_month"] = "2025-06"

    def detect_outliers_audit(self) -> Dict[str, Any]:
        """
        Conducts statistical outlier audit using IQR methodology across numeric parameters.
        Does not discard valid high-acuity patients, but registers audit metrics for clinical rigor.
        """
        logger.info("Auditing clinical distribution outliers using Tukey's IQR criteria...")
        numeric_features = ["length_of_stay", "num_lab_procedures", "num_medications", "total_prior_visits"]
        outlier_summary = {}

        for col in numeric_features:
            q25 = self.df[col].quantile(0.25)
            q75 = self.df[col].quantile(0.75)
            iqr = q75 - q25
            lower_bound = q25 - 1.5 * iqr
            upper_bound = q75 + 1.5 * iqr
            outlier_count = ((self.df[col] < lower_bound) | (self.df[col] > upper_bound)).sum()
            outlier_summary[col] = {
                "Q25": float(q25),
                "Q75": float(q75),
                "IQR": float(iqr),
                "lower_bound": float(lower_bound),
                "upper_bound": float(upper_bound),
                "outlier_count": int(outlier_count),
                "outlier_pct": round(float(outlier_count / len(self.df) * 100), 2)
            }

        self.cleaning_audit_log["outlier_audit"] = outlier_summary
        return outlier_summary

    def run_cleaning_pipeline(self, output_path: str = "data/cleaned_patient_data.csv") -> pd.DataFrame:
        """Executes the full end-to-end cleaning pipeline and saves output."""
        self.load_data()
        self.remove_duplicates()
        self.standardize_column_names()
        self.handle_invalid_and_missing_values()
        self.enforce_data_types()
        self.engineer_calculated_columns()
        self.detect_outliers_audit()

        # Save cleaned dataset
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        self.df.to_csv(output_path, index=False)
        self.cleaning_audit_log["final_row_count"] = len(self.df)
        self.cleaning_audit_log["final_column_count"] = len(self.df.columns)
        logger.info(f"Cleaned dataset saved successfully to {output_path} ({len(self.df):,} rows).")

        return self.df


if __name__ == "__main__":
    raw_path = "data/raw_patient_data.csv"
    clean_path = "data/cleaned_patient_data.csv"
    if len(sys.argv) > 1:
        raw_path = sys.argv[1]
    if len(sys.argv) > 2:
        clean_path = sys.argv[2]

    cleaner = HealthcareDataCleaner(raw_data_path=raw_path)
    df_cleaned = cleaner.run_cleaning_pipeline(output_path=clean_path)

    print("\n--- Data Cleaning Pipeline Audit Report ---")
    print(f"Initial Encounters: {cleaner.cleaning_audit_log['initial_row_count']:,}")
    print(f"Duplicates Removed: {cleaner.cleaning_audit_log['duplicates_removed']:,}")
    print(f"Invalid Gender Records Dropped: {cleaner.cleaning_audit_log['invalid_gender_records']:,}")
    print(f"Invalid Length of Stay Imputed: {cleaner.cleaning_audit_log['invalid_length_of_stay_records']:,}")
    print(f"Final Encounters: {cleaner.cleaning_audit_log['final_row_count']:,}")
    print(f"Columns in Cleaned Dataset: {cleaner.cleaning_audit_log['final_column_count']}")
    print("\n30-Day Readmission Distribution in Cleaned Data:")
    print(df_cleaned["readmission_category"].value_counts(normalize=True).round(4) * 100)
