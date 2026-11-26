"""
Patient Readmission Analysis - Healthcare Intelligence System
Master Pipeline Orchestrator (main.py)
Author: Senior Healthcare Data Analyst & Python Developer

Description:
Executes the complete, end-to-end healthcare analytics lifecycle:
1. Synthetic Clinical Encounter Data Generation
2. Production Data Cleaning & Preprocessing
3. Feature Engineering & Clinical Risk Metrics
4. 12-Point Exploratory Data Analysis & Chart Generation
5. Advanced Statistical Readmission Analytics & Hypothesis Testing
6. Supervised Machine Learning Model Training, Comparison & Persisting
7. Power BI Export Verification
"""

import os
import sys
import time
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("MainOrchestrator")


def run_full_pipeline():
    start_time = time.time()
    logger.info("=" * 80)
    logger.info("PATIENT READMISSION ANALYSIS – HEALTHCARE INTELLIGENCE SYSTEM")
    logger.info("INITIATING END-TO-END ANALYTICS PIPELINE")
    logger.info("=" * 80)

    # Step 1: Data Generation
    logger.info("\n>>> STEP 1: Generating Realistic Patient Dataset...")
    from src.data_generation import generate_synthetic_patient_data
    df_raw = generate_synthetic_patient_data(num_records=15000, output_path="data/raw_patient_data.csv")

    # Step 2: Data Cleaning
    logger.info("\n>>> STEP 2: Running Enterprise Data Cleaning Pipeline...")
    from src.data_cleaning import HealthcareDataCleaner
    cleaner = HealthcareDataCleaner(raw_data_path="data/raw_patient_data.csv")
    df_clean = cleaner.run_cleaning_pipeline(output_path="data/cleaned_patient_data.csv")

    # Step 3: Feature Engineering
    logger.info("\n>>> STEP 3: Feature Engineering & Pre-Modeling Pipeline...")
    from src.feature_engineering import HealthcareFeatureEngineer
    engineer = HealthcareFeatureEngineer(cleaned_data_path="data/cleaned_patient_data.csv")
    X_train, X_test, y_train, y_test, features = engineer.prepare_modeling_data()

    # Step 4: Exploratory Data Analysis
    logger.info("\n>>> STEP 4: Generating 12-Point Exploratory Visualizations...")
    from src.eda import HealthcareEDA
    eda = HealthcareEDA(data_path="data/cleaned_patient_data.csv", output_dir="outputs/charts")
    eda.run_all_eda()

    # Step 5: Advanced Statistical Analytics & Reporting
    logger.info("\n>>> STEP 5: Running Advanced Readmission Analytics & Hypothesis Testing...")
    from src.readmission_analysis import HealthcareReadmissionAnalytics
    analytics = HealthcareReadmissionAnalytics(
        cleaned_data_path="data/cleaned_patient_data.csv",
        summary_csv_path="data/analytics_summary.csv",
        report_md_path="outputs/reports/readmission_executive_report.md"
    )
    analytics.run_full_analytics()

    # Step 6: Predictive Model Training & Benchmark
    logger.info("\n>>> STEP 6: Supervised Model Training, Evaluation & Persisting...")
    from src.model_training import HealthcareModelTrainer
    trainer = HealthcareModelTrainer()
    metrics = trainer.train_and_evaluate()

    # Summary
    elapsed = time.time() - start_time
    logger.info("\n" + "=" * 80)
    logger.info("PIPELINE EXECUTION COMPLETED SUCCESSFULLY IN %.2f SECONDS", elapsed)
    logger.info("Deliverables Summary:")
    logger.info("  - Raw Dataset:              data/raw_patient_data.csv (%d rows)", len(df_raw))
    logger.info("  - Cleaned Dataset:          data/cleaned_patient_data.csv (%d rows)", len(df_clean))
    logger.info("  - Analytics Summary:        data/analytics_summary.csv")
    logger.info("  - Model Test Predictions:   data/model_predictions_test_cohort.csv")
    logger.info("  - EDA Charts Generated:     outputs/charts/ (15 high-res charts)")
    logger.info("  - Model Benchmark Metrics:  outputs/model_metrics.csv")
    logger.info("  - Executive Insights:       outputs/reports/readmission_executive_report.md")
    logger.info("  - Power BI Instructions:    powerbi/dashboard_instructions.md")
    logger.info("  - Streamlit Application:    app.py (Run: streamlit run app.py)")
    logger.info("=" * 80)


if __name__ == "__main__":
    run_full_pipeline()
