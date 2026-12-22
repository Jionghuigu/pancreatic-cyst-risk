from core.content import (
    APP_NAME,
    CODED_OPTIONS,
    CODED_OPTIONS_EN,
    DISCLAIMER_EN,
    DISCLAIMER_ZH,
    FEATURE_DISPLAY_NAMES,
    FEATURE_DISPLAY_NAMES_EN,
    FIELD_HELP,
    FIELD_HELP_EN,
    MANAGEMENT_CATEGORIES,
    MANAGEMENT_CATEGORIES_EN,
    RANGE_LIMITS,
    REUSED_STAGE2_FEATURES,
    RUNTIME_ENV,
    SLIDER_LIMITS,
    STAGE1_GROUPS,
    STAGE2_GROUPS,
)
from core.models import STAGE_1_DIR, STAGE_2_DIR, load_bundle

ALL_FIELDS = [f for group in STAGE1_GROUPS + STAGE2_GROUPS for f in group["fields"]]


def test_app_identity_and_management_categories():
    assert APP_NAME == "PCL-Risk-ML"
    assert MANAGEMENT_CATEGORIES == {
        "low": "低危",
        "intermediate": "中危",
        "high": "高危",
        "intermediate_high": "中/高危",
    }
    assert MANAGEMENT_CATEGORIES_EN == {
        "low": "Low risk",
        "intermediate": "Intermediate risk",
        "high": "High risk",
        "intermediate_high": "Intermediate/high risk",
    }
    assert "investigational use only" in DISCLAIMER_EN.lower()
    assert "not intended to guide clinical decisions" in DISCLAIMER_EN.lower()
    assert DISCLAIMER_ZH
    assert "Python 3.13.13" in RUNTIME_ENV
    assert "LightGBM 4.6.0" in RUNTIME_ENV
    assert "scikit-learn 1.8.0" in RUNTIME_ENV


def test_stage1_has_nine_unique_features():
    features = [f["feature"] for g in STAGE1_GROUPS for f in g["fields"]]
    assert len(features) == 9
    assert len(set(features)) == 9


def test_stage2_covers_eight_features():
    new_features = {f["feature"] for g in STAGE2_GROUPS for f in g["fields"]}
    reused = {feature for feature, _ in REUSED_STAGE2_FEATURES}
    assert len(new_features) == 4
    assert len(new_features | reused) == 8


def test_every_field_has_help_text():
    missing = [f["key"] for f in ALL_FIELDS if not FIELD_HELP.get(f["key"])]
    assert not missing


def test_every_field_and_group_has_english_copy():
    assert all(field.get("label_en") for field in ALL_FIELDS)
    assert all(group.get("title_en") and group.get("caption_en") for group in STAGE1_GROUPS + STAGE2_GROUPS)
    assert all(FIELD_HELP_EN.get(field["key"]) for field in ALL_FIELDS)
    assert set(FEATURE_DISPLAY_NAMES_EN) == set(FEATURE_DISPLAY_NAMES)
    assert {feature: set(options) for feature, options in CODED_OPTIONS_EN.items()} == {
        feature: set(options) for feature, options in CODED_OPTIONS.items()
    }


def test_coded_fields_have_full_dictionary():
    for field in ALL_FIELDS:
        if field["kind"] == "coded":
            mapping = CODED_OPTIONS[field["feature"]]
            assert sorted(mapping) == [0, 1, 2, 3]


def test_range_limits_only_for_number_fields():
    number_keys = {f["key"] for f in ALL_FIELDS if f["kind"] == "number"}
    assert set(RANGE_LIMITS) <= number_keys
    assert set(SLIDER_LIMITS) == number_keys


def test_features_match_model_bundles():
    """content.py 的特征名必须与模型包逐字符一致（防尾随空格等手误）。"""
    stage1 = load_bundle(STAGE_1_DIR, "lgb_model.pkl")
    stage2 = load_bundle(STAGE_2_DIR, "rf_model.pkl")
    s1_features = {f["feature"] for g in STAGE1_GROUPS for f in g["fields"]}
    assert s1_features == set(stage1.selected_features)
    s2_new = {f["feature"] for g in STAGE2_GROUPS for f in g["fields"]}
    s2_reused = {feature for feature, _ in REUSED_STAGE2_FEATURES}
    assert (s2_new | s2_reused) == set(stage2.selected_features)


def test_all_model_features_have_clinical_display_names():
    stage1 = load_bundle(STAGE_1_DIR, "lgb_model.pkl")
    stage2 = load_bundle(STAGE_2_DIR, "rf_model.pkl")
    all_features = set(stage1.selected_features) | set(stage2.selected_features)
    assert all_features <= set(FEATURE_DISPLAY_NAMES)
