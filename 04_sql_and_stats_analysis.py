"""
E-commerce Funnel & Churn Analysis — SQL, Statistical Validation & Churn Model
==============================================================================
Loads generated CSVs into SQLite, executes analytical SQL queries, runs
statistical hypothesis tests, and evaluates a baseline Logistic Regression
churn classifier.

Run:
    python 04_sql_and_stats_analysis.py
"""

import sqlite3
from pathlib import Path
import pandas as pd
from scipy import stats
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent
SQL_DIR = BASE_DIR / "sql"


def run_sql_queries():
    tables = {
        "funnel": pd.read_csv(BASE_DIR / "funnel.csv"),
        "rfm_segments": pd.read_csv(BASE_DIR / "rfm_segments.csv"),
        "churn_features": pd.read_csv(BASE_DIR / "churn_features.csv"),
        "orders": pd.read_csv(BASE_DIR / "orders.csv"),
    }
    with sqlite3.connect(":memory:") as con:
        for name, df in tables.items():
            df.to_sql(name, con, index=False, if_exists="replace")

        for sql_file in sorted(SQL_DIR.glob("*.sql")):
            print(f"\n=== SQL: {sql_file.name} ===")
            query = sql_file.read_text(encoding="utf-8")
            res = pd.read_sql_query(query, con)
            print(res.to_string(index=False))


def run_statistical_validation():
    churn = pd.read_csv(BASE_DIR / "churn_features.csv")
    print("\n=== CHI-SQUARE TESTS (CATEGORICAL CHURN DRIVERS) ===")
    for col in ["rfm_segment", "acquisition_channel", "region", "preferred_device"]:
        if col in churn.columns and churn[col].nunique() > 1:
            ct = pd.crosstab(churn[col], churn["churned"])
            chi2, p_val, dof, _ = stats.chi2_contingency(ct)
            print(f"{col:22s} | chi2={chi2:8.3f} | dof={dof:2d} | p={p_val:.6f} | significant={p_val < 0.05}")

    print("\n=== WELCH T-TESTS (CHURNED VS RETAINED MEANS) ===")
    c1 = churn[churn["churned"] == 1]
    c0 = churn[churn["churned"] == 0]
    for metric in ["monetary", "frequency", "recency_days", "avg_order_value"]:
        if metric in churn.columns:
            t_stat, p_val = stats.ttest_ind(c1[metric].dropna(), c0[metric].dropna(), equal_var=False)
            print(
                f"{metric:18s} | churned={c1[metric].mean():8.2f} | retained={c0[metric].mean():8.2f} "
                f"| t={t_stat:7.3f} | p={p_val:.6f} | significant={p_val < 0.05}"
            )


def run_baseline_churn_model():
    churn = pd.read_csv(BASE_DIR / "churn_features.csv")
    feature_cols = [c for c in ["frequency", "monetary", "avg_order_value", "tenure_days"] if c in churn.columns]
    X = churn[feature_cols].fillna(0)
    y = churn["churned"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.25, random_state=42, stratify=y)
    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    clf = LogisticRegression(random_state=42)
    clf.fit(X_train_s, y_train)
    probs = clf.predict_proba(X_test_s)[:, 1]
    auc = roc_auc_score(y_test, probs)

    print(f"\n=== BASELINE LOGISTIC REGRESSION (FEATURES: {feature_cols}) ===")
    print(f"Test ROC-AUC: {auc:.4f}")
    for feat, coef in zip(feature_cols, clf.coef_[0]):
        print(f"  {feat:18s}: coef={coef:+.4f}")


if __name__ == "__main__":
    run_sql_queries()
    run_statistical_validation()
    run_baseline_churn_model()
