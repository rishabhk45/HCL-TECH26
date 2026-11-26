"""
Patient Readmission Analysis - Healthcare Intelligence System
Module: Predictive Machine Learning & Model Evaluation
Author: Senior Healthcare Data Analyst & Python Developer

Description:
Trains, cross-evaluates, and compares three supervised learning models
(Logistic Regression, Decision Tree, Random Forest) for predicting 30-day
unplanned hospital readmissions without data leakage. Generates ROC curves,
confusion matrices, feature importance rankings, and exports model evaluation metrics.
"""

import os
import sys

# Ensure root directory is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import logging
import joblib
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, roc_curve, confusion_matrix, classification_report
)

from src.feature_engineering import HealthcareFeatureEngineer

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("ModelTraining")

plt.style.use("seaborn-v0_8-whitegrid" if "seaborn-v0_8-whitegrid" in plt.style.available else "default")


class HealthcareModelTrainer:
    """
    Trains, validates, benchmarks, and persists predictive healthcare algorithms.
    """

    def __init__(
        self,
        charts_dir: str = "outputs/charts",
        metrics_csv_path: str = "outputs/model_metrics.csv",
        model_save_path: str = "outputs/trained_readmission_model.joblib"
    ):
        self.charts_dir = charts_dir
        self.metrics_csv_path = metrics_csv_path
        self.model_save_path = model_save_path
        self.models = {}
        self.eval_results = []
        self.scaler = StandardScaler()
        os.makedirs(self.charts_dir, exist_ok=True)
        os.makedirs(os.path.dirname(self.metrics_csv_path), exist_ok=True)

    def train_and_evaluate(self) -> pd.DataFrame:
        """Trains Logistic Regression, Decision Tree, and Random Forest, evaluating on test set."""
        engineer = HealthcareFeatureEngineer()
        X_train, X_test, y_train, y_test, feature_names = engineer.prepare_modeling_data()

        logger.info(f"Scaling numeric features for linear models (X shape: {X_train.shape})...")
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        # 1. Define Model Architectures
        candidate_models = {
            "Logistic Regression": {
                "model": LogisticRegression(max_iter=1000, class_weight="balanced", random_state=42),
                "data_train": X_train_scaled,
                "data_test": X_test_scaled
            },
            "Decision Tree": {
                "model": DecisionTreeClassifier(max_depth=6, min_samples_leaf=30, class_weight="balanced", random_state=42),
                "data_train": X_train,
                "data_test": X_test
            },
            "Random Forest": {
                "model": RandomForestClassifier(n_estimators=120, max_depth=10, min_samples_leaf=20, class_weight="balanced", random_state=42, n_jobs=-1),
                "data_train": X_train,
                "data_test": X_test
            }
        }

        eval_summary = []
        predictions_dict = {}
        probabilities_dict = {}

        for model_name, config in candidate_models.items():
            logger.info(f"Training {model_name}...")
            clf = config["model"]
            train_X = config["data_train"]
            test_X = config["data_test"]

            clf.fit(train_X, y_train)
            self.models[model_name] = clf

            y_pred = clf.predict(test_X)
            y_prob = clf.predict_proba(test_X)[:, 1]

            predictions_dict[model_name] = y_pred
            probabilities_dict[model_name] = y_prob

            acc = accuracy_score(y_test, y_pred)
            prec = precision_score(y_test, y_pred, zero_division=0)
            rec = recall_score(y_test, y_pred)
            f1 = f1_score(y_test, y_pred)
            auc = roc_auc_score(y_test, y_prob)

            eval_summary.append({
                "Model": model_name,
                "Accuracy": round(float(acc), 4),
                "Precision": round(float(prec), 4),
                "Recall": round(float(rec), 4),
                "F1 Score": round(float(f1), 4),
                "ROC-AUC": round(float(auc), 4)
            })

            logger.info(f"{model_name} Results -> Accuracy: {acc:.4f}, Recall: {rec:.4f}, ROC-AUC: {auc:.4f}")

        metrics_df = pd.DataFrame(eval_summary)
        metrics_df.to_csv(self.metrics_csv_path, index=False)
        logger.info(f"Model evaluation metrics saved to {self.metrics_csv_path}")

        # 2. Plot ROC Curves
        self.plot_roc_curves(y_test, probabilities_dict)

        # 3. Plot Confusion Matrices
        self.plot_confusion_matrices(y_test, predictions_dict)

        # 4. Plot Feature Importance (Random Forest)
        rf_model = self.models["Random Forest"]
        self.plot_feature_importance(rf_model, feature_names)

        # 5. Persist best production model (Random Forest) and metadata pipeline
        logger.info("Persisting production model package...")
        model_payload = {
            "model": rf_model,
            "scaler": self.scaler,
            "feature_names": feature_names,
            "metrics": eval_summary
        }
        joblib.dump(model_payload, self.model_save_path)
        logger.info(f"Model package successfully saved to: {self.model_save_path}")

        # 6. Generate export dataset with predictions for Power BI Page 5
        self.generate_powerbi_predictions_export(test_X, y_test, y_pred, y_prob)

        return metrics_df

    def plot_roc_curves(self, y_test: pd.Series, probabilities_dict: Dict[str, np.ndarray]) -> None:
        """Generates comparative ROC Curves with AUC markers."""
        plt.figure(figsize=(9, 7))
        colors = {"Logistic Regression": "#3498db", "Decision Tree": "#e67e22", "Random Forest": "#2ecc71"}

        for name, probs in probabilities_dict.items():
            fpr, tpr, _ = roc_curve(y_test, probs)
            auc = roc_auc_score(y_test, probs)
            plt.plot(fpr, tpr, label=f"{name} (AUC = {auc:.3f})", color=colors.get(name, "#333333"), linewidth=2.5)

        plt.plot([0, 1], [0, 1], "k--", alpha=0.6, label="Random Guess (AUC = 0.500)")
        plt.xlabel("False Positive Rate (1 - Specificity)", fontsize=11)
        plt.ylabel("True Positive Rate (Sensitivity / Recall)", fontsize=11)
        plt.title("Receiver Operating Characteristic (ROC) Curve Comparison", fontsize=13, fontweight="bold", pad=15)
        plt.legend(loc="lower right", fontsize=10.5)

        save_path = os.path.join(self.charts_dir, "model_01_roc_curves.png")
        plt.tight_layout()
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_confusion_matrices(self, y_test: pd.Series, predictions_dict: Dict[str, np.ndarray]) -> None:
        """Plots confusion matrices side-by-side."""
        fig, axes = plt.subplots(1, 3, figsize=(16, 5))

        for idx, (name, preds) in enumerate(predictions_dict.items()):
            cm = confusion_matrix(y_test, preds)
            sns.heatmap(
                cm, annot=True, fmt="d", cmap="Blues", ax=axes[idx],
                cbar=False, annot_kws={"size": 13, "weight": "bold"}
            )
            axes[idx].set_title(f"{name}\nConfusion Matrix", fontsize=12, fontweight="bold")
            axes[idx].set_xlabel("Predicted 30-Day Readmission", fontsize=10)
            axes[idx].set_ylabel("Actual 30-Day Readmission", fontsize=10)
            axes[idx].set_xticklabels(["No Readmit (0)", "Readmitted (1)"])
            axes[idx].set_yticklabels(["No Readmit (0)", "Readmitted (1)"])

        plt.tight_layout()
        save_path = os.path.join(self.charts_dir, "model_02_confusion_matrices.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def plot_feature_importance(self, model: RandomForestClassifier, feature_names: List[str]) -> None:
        """Plots top 15 clinical predictor features."""
        importances = model.feature_importances_
        feat_df = pd.DataFrame({"Feature": feature_names, "Importance": importances})
        feat_df = feat_df.sort_values(by="Importance", ascending=False).head(15)

        plt.figure(figsize=(10, 7))
        bars = plt.barh(feat_df["Feature"], feat_df["Importance"], color="#16a085")
        plt.title("Top 15 Predictive Factors for 30-Day Readmission (Random Forest)", fontsize=13, fontweight="bold", pad=15)
        plt.xlabel("Gini Feature Importance", fontsize=11)
        plt.gca().invert_yaxis()

        for bar in bars:
            width = bar.get_width()
            plt.text(width + 0.002, bar.get_y() + bar.get_height() / 2., f"{width:.3f}", ha="left", va="center", fontsize=9, fontweight="bold")

        plt.tight_layout()
        save_path = os.path.join(self.charts_dir, "model_03_feature_importance.png")
        plt.savefig(save_path, dpi=300)
        plt.close()
        logger.info(f"Generated: {save_path}")

    def generate_powerbi_predictions_export(
        self,
        X_test: pd.DataFrame,
        y_test: pd.Series,
        y_pred: np.ndarray,
        y_prob: np.ndarray
    ) -> None:
        """Exports a test cohort with actual vs predicted values for Power BI Page 5 integration."""
        export_df = X_test.copy()
        export_df["actual_readmitted_30d"] = y_test.values
        export_df["predicted_readmitted_30d"] = y_pred
        export_df["predicted_risk_probability"] = np.round(y_prob, 4)
        export_df["risk_tier"] = pd.cut(
            export_df["predicted_risk_probability"],
            bins=[0.0, 0.30, 0.60, 1.0],
            labels=["Low Risk (<30%)", "Moderate Risk (30-60%)", "High Risk (>60%)"]
        )

        out_path = "data/model_predictions_test_cohort.csv"
        export_df.to_csv(out_path, index=False)
        logger.info(f"Exported test predictions dataset for Power BI to: {out_path}")


if __name__ == "__main__":
    trainer = HealthcareModelTrainer()
    metrics = trainer.train_and_evaluate()
    print("\n--- Model Evaluation Benchmark Summary ---")
    print(metrics.to_string(index=False))
