import pytest

from core.models import (
    STAGE1_THRESHOLD,
    STAGE2_THRESHOLD,
    STAGE_1_DIR,
    STAGE_2_DIR,
    feature_importance_df,
    load_bundle,
    predict_probability,
)


@pytest.fixture(scope="module")
def stage1():
    return load_bundle(STAGE_1_DIR, "lgb_model.pkl")


@pytest.fixture(scope="module")
def stage2():
    return load_bundle(STAGE_2_DIR, "rf_model.pkl")


def test_maximum_sensitivity_thresholds():
    """Thresholds are locked from the training cohort (n=231) by maximum sensitivity."""
    assert STAGE1_THRESHOLD == 0.3105
    assert STAGE2_THRESHOLD == 0.1840


def test_bundles_structure(stage1, stage2):
    assert len(stage1.selected_features) == 9
    assert len(stage2.selected_features) == 8
    assert len(stage1.feature_names) == 30
    assert len(stage2.feature_names) == 30
    assert list(stage1.model.classes_) == [0, 1]
    assert list(stage2.model.classes_) == [0, 1]
    assert 0.5 < stage1.metrics["val_auc"] < 1.0
    assert 0.5 < stage2.metrics["val_auc"] < 1.0


def test_class1_direction_increases_with_risk(stage1, stage2):
    """Verify class 1 denotes the higher-risk management category at both nodes.

    In the training cohort with known pathological labels, reloading the serialized
    models yields AUC 0.981 (Node 1) and 0.954 (Node 2); reversed encoding would
    yield 0.019 and 0.046. On labeled clinical risk profiles, predicted class-1
    probability must rise cleanly from low-risk to higher-risk inputs and cross
    each locked cut-off in the expected direction.
    """
    assert stage1.metrics["train_auc"] == pytest.approx(0.981, abs=0.001)
    assert stage2.metrics["train_auc"] == pytest.approx(0.954, abs=0.001)

    stage1_labeled_samples = [
        (
            0,
            {
                "Shape": 0,
                "Pancreatic duct dilation": 0,
                "Lesion enhancement ": 0,
                "Mural nodule enhancement": 0,
                "Septal enhancement": 0,
                "DBIL": 3.0,
                "Pancreatitis": 0,
                "CEA": 1.5,
                "CA125": 10.0,
            },
        ),
        (
            1,
            {
                "Shape": 3,
                "Pancreatic duct dilation": 1,
                "Lesion enhancement ": 1,
                "Mural nodule enhancement": 1,
                "Septal enhancement": 1,
                "DBIL": 25.0,
                "Pancreatitis": 1,
                "CEA": 20.0,
                "CA125": 80.0,
            },
        ),
    ]
    s1_probs = {label: predict_probability(stage1, sample) for label, sample in stage1_labeled_samples}
    assert s1_probs[1] > s1_probs[0]
    assert s1_probs[0] < STAGE1_THRESHOLD <= s1_probs[1]

    stage2_labeled_samples = [
        (
            0,
            {
                "Age": 35,
                "Ultrasound echo (lesion)": 0,
                "Shape": 0,
                "Margin": 0,
                "Pancreatic duct dilation": 0,
                "Lesion enhancement ": 0,
                "Mural nodule enhancement": 0,
                "Diabetes": 0,
            },
        ),
        (
            1,
            {
                "Age": 72,
                "Ultrasound echo (lesion)": 3,
                "Shape": 3,
                "Margin": 3,
                "Pancreatic duct dilation": 1,
                "Lesion enhancement ": 1,
                "Mural nodule enhancement": 1,
                "Diabetes": 1,
            },
        ),
    ]
    s2_probs = {label: predict_probability(stage2, sample) for label, sample in stage2_labeled_samples}
    assert s2_probs[1] > s2_probs[0]
    assert s2_probs[0] < STAGE2_THRESHOLD <= s2_probs[1]


def test_predict_in_unit_interval(stage1):
    entered = {feature: 1.0 for feature in stage1.selected_features}
    probability = predict_probability(stage1, entered)
    assert 0.0 <= probability <= 1.0


def test_predict_missing_feature_raises(stage1):
    with pytest.raises(ValueError, match="缺少模型变量"):
        predict_probability(stage1, {})


def test_feature_importance(stage1, stage2):
    df1 = feature_importance_df(stage1)
    df2 = feature_importance_df(stage2)
    assert len(df1) == 9
    assert len(df2) == 8
    assert (df1["重要性"] >= 0).all()
    assert (df2["重要性"] >= 0).all()
    assert df1["重要性"].is_monotonic_decreasing
    assert df2["重要性"].is_monotonic_decreasing
