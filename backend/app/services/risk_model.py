"""Real scikit-learn Sprint Delay & Rework Risk Predictor with feature attribution."""

import json
from typing import Dict, List, Tuple
import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from app.config import ARTIFACTS_DIR, HISTORICAL_DATA_PATH, METRICS_PATH, MODEL_BUNDLE_PATH
from app.schemas import FeatureContribution

FEATURE_COLUMNS = [
    "story_points",
    "dependency_count",
    "reviewer_load",
    "pr_churn_lines",
    "spec_revisions",
    "cross_team_handoffs",
    "ambiguity_score",
    "has_unanswered_question",
    "is_cross_lingual",
]

FEATURE_LABELS = {
    "story_points": "Story Points",
    "dependency_count": "Service Dependencies",
    "reviewer_load": "Reviewer Load (0-1)",
    "pr_churn_lines": "PR Churn (LOC)",
    "spec_revisions": "Spec Revisions",
    "cross_team_handoffs": "Cross-Team Handoffs",
    "ambiguity_score": "Spec Ambiguity Score",
    "has_unanswered_question": "Unanswered Question",
    "is_cross_lingual": "Cross-Lingual Ticket (JP↔EN)",
}

_CACHED_BUNDLE = None


def generate_historical_dataset(n_samples: int = 750, seed: int = 42) -> pd.DataFrame:
    """Synthesize a realistic Jira-like bilingual engineering dataset calibrated to agile delay drivers."""
    rng = np.random.default_rng(seed)
    story_points = rng.choice([1, 2, 3, 5, 8, 13], size=n_samples, p=[0.10, 0.16, 0.24, 0.26, 0.17, 0.07])
    dependency_count = rng.poisson(lam=2.1, size=n_samples).clip(0, 10)
    reviewer_load = rng.uniform(0.15, 0.98, size=n_samples).round(2)
    pr_churn_lines = (story_points * rng.uniform(28, 75, size=n_samples) + rng.normal(0, 45, size=n_samples)).clip(20, 1400).astype(int)
    spec_revisions = rng.poisson(lam=1.6, size=n_samples).clip(0, 8)
    cross_team_handoffs = rng.integers(1, 7, size=n_samples)
    is_cross_lingual = rng.binomial(1, 0.52, size=n_samples)
    ambiguity_score = (
        20
        + is_cross_lingual * rng.uniform(8, 22, size=n_samples)
        + spec_revisions * rng.uniform(4, 9, size=n_samples)
        + rng.normal(0, 10, size=n_samples)
    ).clip(8, 95).round(0).astype(int)
    has_unanswered_question = rng.binomial(1, np.clip(0.12 + ambiguity_score / 220.0, 0.1, 0.72), size=n_samples)

    # Log-odds reflecting empirical software-engineering sprint spillover drivers
    logit = (
        -4.15
        + 0.16 * story_points
        + 0.34 * dependency_count
        + 2.15 * reviewer_load
        + 0.0022 * pr_churn_lines
        + 0.38 * spec_revisions
        + 0.22 * cross_team_handoffs
        + 0.028 * ambiguity_score
        + 0.85 * has_unanswered_question
        + 0.42 * is_cross_lingual
        + rng.normal(0, 0.55, size=n_samples)
    )
    prob = 1.0 / (1.0 + np.exp(-logit))
    delayed = rng.binomial(1, prob)

    df = pd.DataFrame(
        {
            "story_points": story_points,
            "dependency_count": dependency_count,
            "reviewer_load": reviewer_load,
            "pr_churn_lines": pr_churn_lines,
            "spec_revisions": spec_revisions,
            "cross_team_handoffs": cross_team_handoffs,
            "ambiguity_score": ambiguity_score,
            "has_unanswered_question": has_unanswered_question,
            "is_cross_lingual": is_cross_lingual,
            "delayed": delayed,
        }
    )
    return df


def train_and_save_models() -> dict:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    df = generate_historical_dataset(n_samples=750, seed=42)
    df.to_csv(HISTORICAL_DATA_PATH, index=False)

    X = df[FEATURE_COLUMNS]
    y = df["delayed"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    candidates = {
        "LogisticRegression": Pipeline(
            [("scaler", StandardScaler()), ("clf", LogisticRegression(max_iter=1000, random_state=42))]
        ),
        "RandomForest": RandomForestClassifier(
            n_estimators=180, max_depth=8, min_samples_leaf=4, random_state=42
        ),
        "GradientBoosting": GradientBoostingClassifier(
            n_estimators=140, max_depth=3, learning_rate=0.06, random_state=42
        ),
    }

    comparisons = []
    best_name = ""
    best_auc = -1.0
    best_model = None
    best_cm = [[0, 0], [0, 0]]

    for name, model in candidates.items():
        model.fit(X_train, y_train)
        y_prob = model.predict_proba(X_test)[:, 1]
        y_pred = (y_prob >= 0.5).astype(int)

        auc = float(roc_auc_score(y_test, y_prob))
        acc = float(accuracy_score(y_test, y_pred))
        prec = float(precision_score(y_test, y_pred, zero_division=0))
        rec = float(recall_score(y_test, y_pred, zero_division=0))
        f1 = float(f1_score(y_test, y_pred, zero_division=0))

        comparisons.append(
            {
                "model_name": name,
                "roc_auc": round(auc, 4),
                "accuracy": round(acc, 4),
                "precision": round(prec, 4),
                "recall": round(rec, 4),
                "f1_score": round(f1, 4),
            }
        )

        if auc > best_auc:
            best_auc = auc
            best_name = name
            best_model = model
            best_cm = confusion_matrix(y_test, y_pred).tolist()

    # Global feature importances
    if hasattr(best_model, "feature_importances_"):
        raw_imp = best_model.feature_importances_
    else:
        raw_imp = np.abs(best_model.named_steps["clf"].coef_[0])
        raw_imp = raw_imp / np.sum(raw_imp)

    feature_importances = sorted(
        [
            {"feature": col, "label": FEATURE_LABELS[col], "importance": round(float(val), 4)}
            for col, val in zip(FEATURE_COLUMNS, raw_imp)
        ],
        key=lambda x: x["importance"],
        reverse=True,
    )

    medians = {col: float(X_train[col].median()) for col in FEATURE_COLUMNS}
    bundle = {
        "model_name": best_name,
        "model": best_model,
        "medians": medians,
        "feature_columns": FEATURE_COLUMNS,
        "sklearn_version": sklearn.__version__,
    }
    joblib.dump(bundle, MODEL_BUNDLE_PATH)

    metrics = {
        "dataset_size": len(df),
        "train_size": len(X_train),
        "test_size": len(X_test),
        "positive_rate": round(float(y.mean()), 3),
        "best_model": best_name,
        "best_roc_auc": round(best_auc, 4),
        "confusion_matrix": best_cm,
        "model_comparison": sorted(comparisons, key=lambda x: x["roc_auc"], reverse=True),
        "feature_importances": feature_importances,
    }
    METRICS_PATH.write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    global _CACHED_BUNDLE
    _CACHED_BUNDLE = bundle
    return metrics


def load_bundle() -> dict:
    global _CACHED_BUNDLE
    if _CACHED_BUNDLE is not None:
        return _CACHED_BUNDLE
    if not MODEL_BUNDLE_PATH.exists() or not METRICS_PATH.exists():
        train_and_save_models()
    try:
        bundle = joblib.load(MODEL_BUNDLE_PATH)
        if bundle.get("sklearn_version") != sklearn.__version__:
            train_and_save_models()
            bundle = joblib.load(MODEL_BUNDLE_PATH)
        # Smoke check to catch pickled estimator incompatibilities across sklearn versions
        sample = pd.DataFrame([bundle["medians"]], columns=FEATURE_COLUMNS)
        bundle["model"].predict_proba(sample)
    except Exception:
        train_and_save_models()
        bundle = joblib.load(MODEL_BUNDLE_PATH)
    _CACHED_BUNDLE = bundle
    return _CACHED_BUNDLE


def load_metrics() -> dict:
    if not METRICS_PATH.exists():
        return train_and_save_models()
    return json.loads(METRICS_PATH.read_text(encoding="utf-8"))


def risk_level_from_prob(prob: float) -> str:
    if prob >= 0.72:
        return "Critical"
    if prob >= 0.50:
        return "High"
    if prob >= 0.30:
        return "Medium"
    return "Low"


def predict_ticket_risk(features: Dict[str, float]) -> Tuple[float, str, str, List[FeatureContribution], List[str]]:
    bundle = load_bundle()
    model = bundle["model"]
    medians = bundle["medians"]
    model_name = bundle["model_name"]

    row = {col: float(features.get(col, medians[col])) for col in FEATURE_COLUMNS}
    df_row = pd.DataFrame([row], columns=FEATURE_COLUMNS)
    base_prob = float(model.predict_proba(df_row)[0, 1])

    # Local perturbation attribution (SHAP-style baseline delta vs training median)
    contributions: List[FeatureContribution] = []
    for col in FEATURE_COLUMNS:
        alt_row = row.copy()
        alt_row[col] = medians[col]
        alt_prob = float(model.predict_proba(pd.DataFrame([alt_row], columns=FEATURE_COLUMNS))[0, 1])
        impact = round(base_prob - alt_prob, 4)
        contributions.append(
            FeatureContribution(
                feature=col,
                label=FEATURE_LABELS[col],
                value=round(row[col], 2),
                impact=impact,
                direction="increases_risk" if impact >= 0 else "reduces_risk",
            )
        )
    contributions.sort(key=lambda c: abs(c.impact), reverse=True)

    recommendations = []
    if row["reviewer_load"] >= 0.75:
        recommendations.append("Reassign PR reviewer to reduce queue bottleneck (>75% reviewer load).")
    if row["has_unanswered_question"] >= 1:
        recommendations.append("Resolve open clarification question with Tokyo stakeholder before coding continues.")
    if row["ambiguity_score"] >= 50:
        recommendations.append("Freeze acceptance criteria checklist and attach JP↔EN glossary definitions.")
    if row["story_points"] >= 8 or row["pr_churn_lines"] >= 400:
        recommendations.append("Split ticket into two smaller PRs (<250 LOC each) to accelerate cross-timezone review.")
    if row["dependency_count"] >= 3:
        recommendations.append("Run contract/API mock check early to unblock downstream service dependencies.")
    if not recommendations:
        recommendations.append("Risk profile is healthy; proceed with standard automated Spec-to-PR gate.")

    return (
        round(base_prob, 4),
        risk_level_from_prob(base_prob),
        model_name,
        contributions[:6],
        recommendations[:4],
    )
