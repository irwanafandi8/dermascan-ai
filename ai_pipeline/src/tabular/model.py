"""Tabular model definitions and training helpers (LightGBM + 4 baselines, T2.2)."""

from __future__ import annotations

from typing import Any

import lightgbm as lgb
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.svm import SVC

from src.common.class_mapping import CANONICAL_CLASSES, assert_class_order


def build_canonical_label_encoder() -> LabelEncoder:
    """Create a LabelEncoder strictly locked to CANONICAL_CLASSES alphabetical order."""
    le = LabelEncoder()
    le.fit(CANONICAL_CLASSES)
    assert_class_order(le.classes_, CANONICAL_CLASSES)
    return le


def train_lightgbm(
    X_train: np.ndarray,
    y_train: np.ndarray,
    X_val: np.ndarray,
    y_val: np.ndarray,
    lgbm_cfg: dict[str, Any],
) -> lgb.LGBMClassifier:
    """Train primary LightGBM classifier with early stopping on validation split."""
    params = dict(lgbm_cfg)
    early_stopping_rounds = int(params.pop("early_stopping_rounds", 30))

    model = lgb.LGBMClassifier(
        objective=params.get("objective", "multiclass"),
        num_class=int(params.get("num_class", len(CANONICAL_CLASSES))),
        class_weight=params.get("class_weight", "balanced"),
        n_estimators=int(params.get("n_estimators", 300)),
        learning_rate=float(params.get("learning_rate", 0.05)),
        num_leaves=int(params.get("num_leaves", 15)),
        min_child_samples=int(params.get("min_child_samples", 10)),
        subsample=float(params.get("subsample", 0.8)),
        colsample_bytree=float(params.get("colsample_bytree", 0.8)),
        random_state=int(params.get("random_state", 42)),
        verbose=-1,
    )
    model.fit(
        X_train,
        y_train,
        eval_set=[(X_val, y_val)],
        callbacks=[lgb.early_stopping(stopping_rounds=early_stopping_rounds, verbose=False)],
    )

    assert list(model.classes_) == list(range(len(CANONICAL_CLASSES))), (
        f"LightGBM classes_ mismatch: {model.classes_}"
    )
    return model


def train_baselines(
    X_train: np.ndarray,
    y_train: np.ndarray,
    baselines_cfg: dict[str, Any],
    seed: int = 42,
) -> dict[str, Any]:
    """Train 4 comparison baseline models on the exact same encoded train split."""
    rf_cfg = baselines_cfg.get("random_forest", {})
    svm_cfg = baselines_cfg.get("svm", {})
    knn_cfg = baselines_cfg.get("knn", {})

    models: dict[str, Any] = {
        "RandomForest": RandomForestClassifier(
            n_estimators=int(rf_cfg.get("n_estimators", 300)),
            class_weight=rf_cfg.get("class_weight", "balanced"),
            random_state=int(rf_cfg.get("random_state", seed)),
            n_jobs=-1,
        ),
        "SVM": Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                (
                    "clf",
                    SVC(
                        probability=bool(svm_cfg.get("probability", True)),
                        class_weight=svm_cfg.get("class_weight", "balanced"),
                        random_state=int(svm_cfg.get("random_state", seed)),
                    ),
                ),
            ]
        ),
        "KNN": Pipeline(
            steps=[
                ("scaler", StandardScaler()),
                ("clf", KNeighborsClassifier(n_neighbors=int(knn_cfg.get("n_neighbors", 7)))),
            ]
        ),
        "NaiveBayes (GaussianNB)": GaussianNB(),
    }

    trained: dict[str, Any] = {}
    for name, clf in models.items():
        clf.fit(X_train, y_train)
        classes = clf.classes_ if hasattr(clf, "classes_") else clf[-1].classes_
        assert list(classes) == list(range(len(CANONICAL_CLASSES))), (
            f"{name} classes_ mismatch: {classes}"
        )
        trained[name] = clf
    return trained
