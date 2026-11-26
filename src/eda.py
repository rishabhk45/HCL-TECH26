"""
Patient Readmission Analysis - Healthcare Intelligence System
Module: Exploratory Data Analysis & Visualizations
Author: Senior Healthcare Data Analyst & Python Developer

Description:
Executes the comprehensive 12-point healthcare exploratory data analysis.
Generates publication-quality charts saved to `outputs/charts/` using Matplotlib & Seaborn.
"""

import os
import sys
import logging
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("HealthcareEDA")

# Set global aesthetic style
plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")
plt.rcParams["font.sans-serif"] = "DejaVu Sans"
plt.rcParams["axes.edgecolor"] = "#cccccc"
plt.rcParams["axes.linewidth"] = 0.8
HEALTHCARE_PALETTE = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b"]


class HealthcareEDA:
    """
    Executes automated exploratory clinical data analysis, statistical breakdowns,
    and high-resolution visualization generation for healthcare executives.
    """

    def __init__(self, data_path: str = "data/cleaned_patient_data.csv", output_dir: str = "outputs/charts"):
        self.data_path = data_path
        self.output_dir = output_dir
        self.df: pd.DataFrame = pd.DataFrame()
        os.makedirs(self.output_dir, exist_ok=True)

    def load_data(self) -> pd.DataFrame:
        if not os.path.exists(self.data_path):
            raise FileNotFoundError(f"Cleaned dataset not found: {self.data_path}")
        self.df = pd.read_csv(self.data_path)
        logger.info(f"Loaded {len(self.df):,} patient records for exploratory analysis.")
        return self.df

    def plot_01_readmission_distribution(self) -> None:
        """1 & 2: Overall and 30-Day Readmission Rates."""
        fig, axes = plt.subplots(1, 2, figsize=(14, 6))

        # Donut chart: 3-class distribution
        status_counts = self.df["readmission_category"].value_counts()
        colors = ["#2b5c8f", "#e28743", "#76b5c5"]
        axes[0].pie(
            status_counts,
            labels=status_counts.index,
            autopct="%1.1f%%",
            startangle=140,
            colors=colors,
            wedgeprops=dict(width=0.4, edgecolor="w")
        )
        axes[0].set_title("Overall Patient Readmission Breakdown", fontsize=13, fontweight="bold", pad=15)

        # Bar chart: 30-Day Readmission Rate benchmark
        rate_30d = (self.df["readmitted_30d_flag"].mean()) * 100
        rate_overall = (self.df["readmitted_overall_flag"].mean()) * 100

        metrics = ["30-Day Readmission Rate", "Overall Readmission Rate"]
        values = [rate_30d, rate_overall]
        bars = axes[1].bar(metrics, values, color=["#d9534f", "#337ab7"], width=0.45)
        axes[1].set_ylabel("Rate (%)", fontsize=11)
        axes[1].set_ylim(0, 100)
        axes[1].set_title("Core Hospital Readmission Benchmarks", fontsize=13, fontweight="bold", pad=15)
        for bar in bars:
            height = bar.get_height()
            axes[1].text(bar.get_x() + bar.get_width() / 2., height + 2, f"{height:.2f}%", ha="center", va="bottom", fontweight="bold")

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_01_readmission_distribution.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_02_readmission_by_age_group(self) -> None:
        """3: Readmission rate by age group."""
        age_order = [
            "[0-10)", "[10-20)", "[20-30)", "[30-40)", "[40-50)",
            "[50-60)", "[60-70)", "[70-80)", "[80-90)", "[90-100)"
        ]
        available_ages = [a for a in age_order if a in self.df["age_group"].unique()]
        age_stats = self.df.groupby("age_group")["readmitted_30d_flag"].agg(["count", "mean"]).reindex(available_ages)
        age_stats["mean_pct"] = age_stats["mean"] * 100

        fig, ax1 = plt.subplots(figsize=(12, 6))
        ax2 = ax1.twinx()

        bars = ax1.bar(age_stats.index, age_stats["count"], color="#b0c4de", alpha=0.65, label="Encounter Volume")
        line = ax2.plot(age_stats.index, age_stats["mean_pct"], color="#b22222", marker="o", linewidth=2.5, label="30-Day Readmission Rate (%)")

        ax1.set_xlabel("Patient Age Bracket", fontsize=11, fontweight="bold")
        ax1.set_ylabel("Total Inpatient Encounters", fontsize=11, color="#2c3e50")
        ax2.set_ylabel("30-Day Readmission Rate (%)", fontsize=11, color="#b22222")
        ax2.set_ylim(0, max(age_stats["mean_pct"]) * 1.3)
        plt.title("Patient Encounter Volume and 30-Day Readmission Rate by Age Bracket", fontsize=13, fontweight="bold", pad=15)

        for i, txt in enumerate(age_stats["mean_pct"]):
            ax2.annotate(f"{txt:.1f}%", (i, txt), textcoords="offset points", xytext=(0, 8), ha="center", fontweight="bold", color="#8b0000")

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_02_readmission_by_age_group.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_03_readmission_by_gender(self) -> None:
        """4: Readmission rate by gender."""
        gender_stats = self.df.groupby("gender")["readmitted_30d_flag"].agg(["count", "mean"]).reset_index()
        gender_stats["mean_pct"] = gender_stats["mean"] * 100

        plt.figure(figsize=(8, 5))
        bars = plt.bar(gender_stats["gender"], gender_stats["mean_pct"], color=["#4682b4", "#e08282"], width=0.45)
        plt.title("30-Day Readmission Rate by Patient Gender", fontsize=13, fontweight="bold", pad=15)
        plt.ylabel("30-Day Readmission Rate (%)", fontsize=11)
        plt.ylim(0, max(gender_stats["mean_pct"]) * 1.3)

        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width() / 2., height + 1, f"{height:.2f}%", ha="center", va="bottom", fontweight="bold")

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_03_readmission_by_gender.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_04_readmission_by_admission_type(self) -> None:
        """5: Readmission rate by admission type."""
        adm_stats = self.df.groupby("admission_type")["readmitted_30d_flag"].agg(["count", "mean"]).reset_index()
        adm_stats = adm_stats.sort_values(by="mean", ascending=False)
        adm_stats["mean_pct"] = adm_stats["mean"] * 100

        plt.figure(figsize=(10, 6))
        bars = plt.barh(adm_stats["admission_type"], adm_stats["mean_pct"], color="#2e8b57")
        plt.title("30-Day Readmission Rate by Admission Acuity Type", fontsize=13, fontweight="bold", pad=15)
        plt.xlabel("30-Day Readmission Rate (%)", fontsize=11)
        plt.xlim(0, max(adm_stats["mean_pct"]) * 1.25)
        plt.gca().invert_yaxis()

        for bar in bars:
            width = bar.get_width()
            plt.text(width + 0.8, bar.get_y() + bar.get_height() / 2., f"{width:.2f}%", ha="left", va="center", fontweight="bold")

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_04_readmission_by_admission_type.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_05_readmission_by_diagnosis(self) -> None:
        """6: Readmission rate by primary diagnosis category."""
        diag_stats = self.df.groupby("primary_diagnosis")["readmitted_30d_flag"].agg(["count", "mean"]).reset_index()
        diag_stats = diag_stats.sort_values(by="mean", ascending=False)
        diag_stats["mean_pct"] = diag_stats["mean"] * 100

        plt.figure(figsize=(11, 6))
        colors = ["#c0392b" if x >= 32 else "#2980b9" for x in diag_stats["mean_pct"]]
        bars = plt.barh(diag_stats["primary_diagnosis"], diag_stats["mean_pct"], color=colors)
        plt.title("30-Day Readmission Rate by Primary Diagnostic Category", fontsize=13, fontweight="bold", pad=15)
        plt.xlabel("30-Day Readmission Rate (%)", fontsize=11)
        plt.xlim(0, max(diag_stats["mean_pct"]) * 1.25)
        plt.gca().invert_yaxis()

        for bar in bars:
            width = bar.get_width()
            plt.text(width + 0.5, bar.get_y() + bar.get_height() / 2., f"{width:.1f}%", ha="left", va="center", fontweight="bold")

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_05_readmission_by_diagnosis.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_06_readmission_by_length_of_stay(self) -> None:
        """7: Readmission rate by hospital stay duration."""
        los_stats = self.df.groupby("length_of_stay")["readmitted_30d_flag"].agg(["count", "mean"]).reset_index()
        los_stats["mean_pct"] = los_stats["mean"] * 100

        plt.figure(figsize=(10, 5))
        plt.plot(los_stats["length_of_stay"], los_stats["mean_pct"], marker="s", color="#8e44ad", linewidth=2.5, markersize=7)
        plt.title("Hospital Stay Duration (LOS) vs. 30-Day Readmission Rate", fontsize=13, fontweight="bold", pad=15)
        plt.xlabel("Length of Stay (Days)", fontsize=11)
        plt.ylabel("30-Day Readmission Rate (%)", fontsize=11)
        plt.ylim(0, max(los_stats["mean_pct"]) * 1.3)

        for _, row in los_stats.iterrows():
            plt.annotate(f"{row['mean_pct']:.1f}%", (row["length_of_stay"], row["mean_pct"]), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8.5)

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_06_readmission_by_length_of_stay.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_07_prior_visits_impact(self) -> None:
        """8: Impact of previous emergency and inpatient visits."""
        fig, axes = plt.subplots(1, 2, figsize=(14, 5))

        # Inpatient visits vs readmission
        inp_stats = self.df.groupby("number_inpatient")["readmitted_30d_flag"].mean() * 100
        axes[0].bar(inp_stats.index.astype(str), inp_stats.values, color="#d35400", width=0.5)
        axes[0].set_title("30-Day Readmission Rate by Prior Inpatient Admissions", fontsize=12, fontweight="bold")
        axes[0].set_xlabel("Number of Prior Inpatient Admissions (Past 12 Mo)", fontsize=10)
        axes[0].set_ylabel("Readmission Rate (%)", fontsize=10)
        for i, val in enumerate(inp_stats.values):
            axes[0].text(i, val + 1, f"{val:.1f}%", ha="center", va="bottom", fontweight="bold")

        # Emergency visits vs readmission
        er_stats = self.df.groupby("number_emergency")["readmitted_30d_flag"].mean() * 100
        axes[1].bar(er_stats.index.astype(str), er_stats.values, color="#c0392b", width=0.5)
        axes[1].set_title("30-Day Readmission Rate by Prior Emergency Room Visits", fontsize=12, fontweight="bold")
        axes[1].set_xlabel("Number of Prior ER Visits (Past 12 Mo)", fontsize=10)
        axes[1].set_ylabel("Readmission Rate (%)", fontsize=10)
        for i, val in enumerate(er_stats.values):
            axes[1].text(i, val + 1, f"{val:.1f}%", ha="center", va="bottom", fontweight="bold")

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_07_prior_visits_impact.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_08_medication_change_impact(self) -> None:
        """9: Medication changes vs readmission."""
        med_stats = self.df.groupby("medication_change")["readmitted_30d_flag"].agg(["count", "mean"]).reset_index()
        med_stats["mean_pct"] = med_stats["mean"] * 100

        plt.figure(figsize=(7, 5))
        bars = plt.bar(med_stats["medication_change"], med_stats["mean_pct"], color=["#16a085", "#e67e22"], width=0.45)
        plt.title("30-Day Readmission Rate: Medication Change vs No Change", fontsize=13, fontweight="bold", pad=15)
        plt.xlabel("Medication Regimen Change During Encounter", fontsize=11)
        plt.ylabel("30-Day Readmission Rate (%)", fontsize=11)
        plt.ylim(0, max(med_stats["mean_pct"]) * 1.3)

        for bar in bars:
            height = bar.get_height()
            plt.text(bar.get_x() + bar.get_width() / 2., height + 1, f"{height:.2f}%", ha="center", va="bottom", fontweight="bold")

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_08_medication_change_impact.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_09_discharge_disposition_risk(self) -> None:
        """10: Readmission rate by discharge disposition."""
        disch_stats = self.df.groupby("discharge_disposition")["readmitted_30d_flag"].agg(["count", "mean"]).reset_index()
        disch_stats = disch_stats.sort_values(by="mean", ascending=False)
        disch_stats["mean_pct"] = disch_stats["mean"] * 100

        plt.figure(figsize=(11, 6))
        bars = plt.barh(disch_stats["discharge_disposition"], disch_stats["mean_pct"], color="#34495e")
        plt.title("30-Day Readmission Rate by Discharge Destination / Disposition", fontsize=13, fontweight="bold", pad=15)
        plt.xlabel("30-Day Readmission Rate (%)", fontsize=11)
        plt.xlim(0, max(disch_stats["mean_pct"]) * 1.25)
        plt.gca().invert_yaxis()

        for bar in bars:
            width = bar.get_width()
            plt.text(width + 0.5, bar.get_y() + bar.get_height() / 2., f"{width:.1f}%", ha="left", va="center", fontweight="bold")

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_09_discharge_disposition_risk.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_10_length_of_stay_distribution(self) -> None:
        """11: Average length of stay & distribution."""
        plt.figure(figsize=(10, 5))
        sns.histplot(
            data=self.df,
            x="length_of_stay",
            hue="readmission_category",
            multiple="dodge",
            bins=14,
            palette=["#3498db", "#e74c3c", "#2ecc71"]
        )
        avg_los = self.df["length_of_stay"].mean()
        plt.axvline(avg_los, color="black", linestyle="--", linewidth=1.8, label=f"Hospital Mean LOS: {avg_los:.2f} Days")
        plt.title("Patient Length of Stay Distribution by Readmission Status", fontsize=13, fontweight="bold", pad=15)
        plt.xlabel("Hospital Stay Duration (Days)", fontsize=11)
        plt.ylabel("Patient Encounter Count", fontsize=11)
        plt.legend()

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_10_length_of_stay_distribution.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_11_medical_specialty_distribution(self) -> None:
        """12: Patient distribution across medical specialties."""
        spec_stats = self.df["medical_specialty"].value_counts().head(10).reset_index()
        spec_stats.columns = ["medical_specialty", "encounter_count"]

        plt.figure(figsize=(11, 6))
        bars = plt.barh(spec_stats["medical_specialty"], spec_stats["encounter_count"], color="#1abc9c")
        plt.title("Top Inpatient Encounters Across Medical Specialties", fontsize=13, fontweight="bold", pad=15)
        plt.xlabel("Patient Encounter Volume", fontsize=11)
        plt.gca().invert_yaxis()

        for bar in bars:
            width = bar.get_width()
            plt.text(width + 25, bar.get_y() + bar.get_height() / 2., f"{width:,}", ha="left", va="center", fontweight="bold")

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_11_medical_specialty_distribution.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_12_clinical_correlation_heatmap(self) -> None:
        """Advanced feature: Correlation analysis among clinical variables."""
        corr_cols = [
            "age_midpoint", "length_of_stay", "num_lab_procedures",
            "num_procedures", "num_medications", "number_outpatient",
            "number_emergency", "number_inpatient", "total_prior_visits",
            "readmitted_30d_flag"
        ]
        corr_matrix = self.df[corr_cols].corr()

        plt.figure(figsize=(10, 8))
        sns.heatmap(
            corr_matrix,
            annot=True,
            fmt=".2f",
            cmap="coolwarm",
            vmin=-0.2,
            vmax=0.6,
            cbar_kws={"label": "Pearson Correlation Coefficient"}
        )
        plt.title("Clinical Correlation Matrix: Readmission & Healthcare Utilization", fontsize=13, fontweight="bold", pad=15)

        plt.tight_layout()
        save_path = os.path.join(self.output_dir, "eda_12_clinical_correlation_heatmap.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def run_all_eda(self) -> None:
        """Executes all 12 exploratory visualizations and analysis passes."""
        logger.info("Executing comprehensive 12-point clinical EDA...")
        self.load_data()
        self.plot_01_readmission_distribution()
        self.plot_02_readmission_by_age_group()
        self.plot_03_readmission_by_gender()
        self.plot_04_readmission_by_admission_type()
        self.plot_05_readmission_by_diagnosis()
        self.plot_06_readmission_by_length_of_stay()
        self.plot_07_prior_visits_impact()
        self.plot_08_medication_change_impact()
        self.plot_09_discharge_disposition_risk()
        self.plot_10_length_of_stay_distribution()
        self.plot_11_medical_specialty_distribution()
        self.plot_12_clinical_correlation_heatmap()
        logger.info(f"All 12 EDA visualizations generated and saved in: {self.output_dir}")


if __name__ == "__main__":
    eda = HealthcareEDA()
    eda.run_all_eda()
