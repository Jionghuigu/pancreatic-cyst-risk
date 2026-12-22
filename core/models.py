from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
STAGE_1_DIR = BASE_DIR / "saved_model-low-vs-intermediate" / "saved_model"
STAGE_2_DIR = BASE_DIR / "saved_model-intermediate-vs-high" / "saved_model"

# Cut-offs derived in the training cohort (n=231) by the maximum-sensitivity
# criterion and locked; not recalculated in either validation cohort.
STAGE1_THRESHOLD = 0.3105
STAGE2_THRESHOLD = 0.1840


@dataclass(frozen=True)
class ModelBundle:
    model: Any
    scaler: Any
    selector: Any
    feature_names: list[str]
    selected_features: list[str]
    metrics: dict[str, Any]


def load_bundle(model_dir: Path, model_filename: str) -> ModelBundle:
    return ModelBundle(
        model=joblib.load(model_dir / model_filename),
        scaler=joblib.load(model_dir / "scaler.pkl"),
        selector=joblib.load(model_dir / "lasso_selector.pkl"),
        feature_names=list(joblib.load(model_dir / "feature_names.pkl")),
        selected_features=list(joblib.load(model_dir / "selected_features.pkl")),
        metrics=dict(joblib.load(model_dir / "model_metrics.pkl")),
    )


@st.cache_resource(show_spinner=False)
def get_bundles() -> tuple[ModelBundle, ModelBundle]:
    """Load both stage bundles once per server process; shared by all pages."""
    return (
        load_bundle(STAGE_1_DIR, "lgb_model.pkl"),
        load_bundle(STAGE_2_DIR, "rf_model.pkl"),
    )


def predict_probability(bundle: ModelBundle, entered_values: dict[str, float]) -> float:
    """Run the exact saved scaler-selector-model chain using only selected inputs."""
    missing = set(bundle.selected_features) - set(entered_values)
    if missing:
        raise ValueError(f"缺少模型变量：{', '.join(sorted(missing))}")

    # Unselected columns are initialized to their training means. The saved selector
    # drops them after scaling, so they cannot influence the final prediction.
    full_row = pd.DataFrame([bundle.scaler.mean_], columns=bundle.feature_names)
    for feature in bundle.selected_features:
        full_row.loc[0, feature] = float(entered_values[feature])

    scaled = bundle.scaler.transform(full_row)
    selected = bundle.selector.transform(scaled)
    # Class 1 denotes the higher-risk management category at each node:
    # Node 1 = intermediate/high risk; Node 2 = high risk.
    probability = bundle.model.predict_proba(selected)[0, 1]
    return float(np.clip(probability, 0.0, 1.0))


def feature_importance_df(bundle: ModelBundle) -> pd.DataFrame:
    """入模变量重要性表（变量名与 selector 输出顺序一一对应），按重要性降序。"""
    df = pd.DataFrame(
        {
            "变量": [name.strip() for name in bundle.selected_features],
            "重要性": bundle.model.feature_importances_,
        }
    )
    return df.sort_values("重要性", ascending=False).reset_index(drop=True)
