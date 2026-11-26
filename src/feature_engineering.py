"""
Patient Readmission Analysis - Healthcare Intelligence System
Module: Feature Engineering & Pre-Modeling Transformations
Author: Senior Healthcare Data Analyst & Python Developer

Description:
Transforms cleaned clinical data into model-ready numerical feature matrices.
Constructs clinical risk indices, utilization severity scores, medication
densities, and encodes categorical dimensions without data leakage.
"""

import os
import sys
import logging
import joblib
import numpy as np
import pandas as pd
from typing import Tuple, List, Dict, Any
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("FeatureEngineering")


class HealthcareFeatureEngineer:
    """
    Constructs clinically validated composite risk scores and produces
    leakage-free train/test datasets for predictive classification.
    """

    def __init__(self, cleaned_data_path: str = "data/cleaned_patient_data.csv"):
        self.cleaned_data_path = cleaned_data_path
        self.df: pd.DataFrame = pd.DataFrame()
        self.scaler = StandardScaler()
        self.feature_names: List[str] = []

    def load_data(self) -> pd.DataFrame:
        """Loads the cleaned patient records."""
        if not os.path.exists(self.cleaned_data_path):
            raise FileNotFoundError(f"Cleaned dataset not found at: {self.cleaned_data_path}")
        self.df = pd.read_csv(self.cleaned_data_path)
        logger.info(f"Loaded cleaned dataset with {len(self.df):,} rows and {len(self.df.columns)} columns.")
        return self.df

    def engineer_clinical_indices(self) -> pd.DataFrame:
        """
        Constructs specialized clinical indicators:
        - Utilization Severity Score: (Inpatient * 3) + (Emergency * 2) + (Outpatient * 1)
        - Medication Intensity Ratio: num_medications / (length_of_stay + 1)
        - Lab Intensity Ratio: num_lab_procedures / (length_of_stay + 1)
        - Glycemic Discordance Index: Flag if A1C > 8% but no medication change occurred
        - Cardiac or Diabetic Inpatient Flag
        """
        logger.info("Computing composite clinical severity indices...")

        # 1. Utilization Severity Score (weighted historical healthcare demand)
        self.df["utilization_severity_score"] = (
            (self.df["number_inpatient"] * 3.0) +
            (self.df["number_emergency"] * 2.0) +
            (self.df["number_outpatient"] * 1.0)
        )

        # 2. Daily Treatment Density
        self.df["medication_intensity_ratio"] = self.df["num_medications"] / (self.df["length_of_stay"] + 0.5)
        self.df["lab_intensity_ratio"] = self.df["num_lab_procedures"] / (self.df["length_of_stay"] + 0.5)

        # 3. High Risk Diagnostic Cohort (Circulatory, Diabetes, or Respiratory)
        self.df["is_cardiopulmonary_or_diabetes"] = self.df["primary_diagnosis"].isin(
            ["Circulatory", "Diabetes", "Respiratory"]
        ).astype(int)

        # 4. Glycemic Care Opportunity Gap: Poorly controlled A1C (>8%) without therapeutic modification
        self.df["uncontrolled_a1c_no_med_change"] = (
            (self.df["hba1c_result"] == ">8") & (self.df["medication_change"] == "No")
        ).astype(int)

        # 5. Complex Vulnerability Score (Multi-morbidity surrogate)
        self.df["clinical_vulnerability_score"] = (
            self.df["polypharmacy_flag"] * 1.5 +
            self.df["high_utilizer_flag"] * 2.0 +
            self.df["is_cardiopulmonary_or_diabetes"] * 1.0 +
            (self.df["length_of_stay"] >= 6).astype(int) * 1.2
        )

        logger.info("Clinical severity features engineered successfully.")
        return self.df

    def prepare_modeling_data(
        self,
        target_col: str = "readmitted_30d_flag",
        test_size: float = 0.20,
        random_state: int = 42
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.Series, pd.Series, List[str]]:
        """
        Selects valid clinical predictors (excluding future or identifier leakage),
        encodes categorical attributes with pd.get_dummies, and splits into train/test sets.
        """
        self.load_data()
        self.engineer_clinical_indices()

        # Define candidate features available at discharge (NO target leakage)
        numeric_features = [
            "age_midpoint",
            "length_of_stay",
            "num_lab_procedures",
            "num_procedures",
            "num_medications",
            "number_outpatient",
            "number_emergency",
            "number_inpatient",
            "total_prior_visits",
            "utilization_severity_score",
            "medication_intensity_ratio",
            "lab_intensity_ratio",
            "clinical_vulnerability_score",
            "high_utilizer_flag",
            "polypharmacy_flag",
            "has_prior_emergency",
            "has_prior_inpatient",
            "is_cardiopulmonary_or_diabetes",
            "uncontrolled_a1c_no_med_change"
        ]

        categorical_features = [
            "gender",
            "race",
            "admission_type",
            "discharge_disposition",
            "primary_diagnosis",
            "glucose_test_result",
            "hba1c_result",
            "insulin_prescribed",
            "medication_change",
            "diabetes_medication"
        ]

        # Extract X and y
        y = self.df[target_col].astype(int)

        # One-hot encode categoricals with drop_first to prevent multicollinearity
        encoded_cats = pd.get_dummies(self.df[categorical_features], drop_first=True, dtype=int)
        X = pd.concat([self.df[numeric_features], encoded_cats], axis=1)
        self.feature_names = list(X.columns)

        logger.info(f"Total candidate predictors constructed: {len(self.feature_names)}")
        logger.info(f"Target distribution ('{target_col}'): {y.value_counts().to_dict()}")

        # Train-test split with stratification on target
        X_train, X_test, y_train, y_test = train_test_split(
            X, y,
            test_size=test_size,
            random_state=random_state,
            stratify=y
        )

        logger.info(f"Train set: {X_train.shape[0]:,} samples | Test set: {X_test.shape[0]:,} samples")
        return X_train, X_test, y_train, y_test, self.feature_names


if __name__ == "__main__":
    engineer = HealthcareFeatureEngineer()
    X_train, X_test, y_train, y_test, feature_names = engineer.prepare_modeling_data()
    print("\nFeature Engineering Verification:")
    print(f"X_train shape: {X_train.shape}")
    print(f"X_test shape: {X_test.shape}")
    print(f"Features preview (first 10): {feature_names[:10]}")
    print(f"Positive 30-day readmissions in train: {y_train.sum()} ({y_train.mean():.2%})")
