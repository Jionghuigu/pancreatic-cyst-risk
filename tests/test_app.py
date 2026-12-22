from pathlib import Path

from streamlit.testing.v1 import AppTest

from core.content import APP_NAME, DISCLAIMER_EN, RUNTIME_ENV
from core.models import STAGE1_THRESHOLD, STAGE2_THRESHOLD

ROOT = Path(__file__).resolve().parent.parent
APP = str(ROOT / "app.py")


def _fill_stage1(
    at,
    *,
    shape=1,
    duct=1,
    lesion_enh=1,
    mural_enh=1,
    septal_enh=1,
    pancreatitis=1,
    dbil=1.0,
    cea=1.0,
    ca125=1.0,
):
    at.selectbox(key="s1_shape").set_value(shape)
    at.radio(key="s1_duct").set_value(duct)
    at.radio(key="s1_lesion_enh").set_value(lesion_enh)
    at.radio(key="s1_mural_enh").set_value(mural_enh)
    at.radio(key="s1_septal_enh").set_value(septal_enh)
    at.radio(key="s1_pancreatitis").set_value(pancreatitis)
    at.number_input(key="s1_dbil").set_value(dbil)
    at.number_input(key="s1_cea").set_value(cea)
    at.number_input(key="s1_ca125").set_value(ca125)
    at.run()


def _fill_stage2(at, *, age=60, diabetes=1, echo=2, margin=2):
    at.number_input(key="s2_age").set_value(age)
    at.radio(key="s2_diabetes").set_value(diabetes)
    at.selectbox(key="s2_echo").set_value(echo)
    at.selectbox(key="s2_margin").set_value(margin)
    at.run()


def _all_markdown(at) -> str:
    return "\n".join(m.value or "" for m in at.markdown)


def test_app_renders_chinese_default_with_english_disclaimer_and_footer():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    rendered = _all_markdown(at)
    assert APP_NAME in rendered
    assert "低危 vs 中/高危" in rendered
    assert "最大敏感度切点 31.05%" in rendered
    assert DISCLAIMER_EN in rendered
    assert RUNTIME_ENV in rendered
    assert any("模型说明与变量重要性" in (e.label or "") for e in at.expander)


def test_english_interface_translates_form_and_empty_state():
    at = AppTest.from_file(APP, default_timeout=60).run()
    at.radio(key="ui_language").set_value("English").run()

    assert not at.exception
    rendered = _all_markdown(at)
    assert APP_NAME in rendered
    assert "Guideline-recommended management category" in rendered
    assert "Low vs intermediate/high risk" in rendered
    assert "maximum-sensitivity cut-off 31.05%" in rendered
    assert DISCLAIMER_EN in rendered
    assert RUNTIME_ENV in rendered
    assert at.selectbox(key="s1_shape").label == "Lesion shape"
    assert at.button(key="s1_run").label == "9 fields remaining"
    assert "Awaiting screening data" in rendered
    assert any("Model information and variable importance" in (e.label or "") for e in at.expander)


def test_language_switch_preserves_inputs_and_result():
    at = AppTest.from_file(APP, default_timeout=60).run()
    _fill_stage1(at)
    at.button(key="s1_run").click().run()
    probability = at.session_state["stage1_probability"]

    at.radio(key="ui_language").set_value("English").run()

    assert at.session_state["stage1_probability"] == probability
    assert at.selectbox(key="s1_shape").value == 1
    assert at.selectbox(key="s1_shape").proto.set_value is True
    assert at.selectbox(key="s1_shape").proto.raw_value == "1 · Fairly regular"
    assert at.radio(key="s1_duct").value == 1
    assert at.radio(key="s1_duct").proto.set_value is True
    assert at.radio(key="s1_duct").proto.raw_value == "Yes"
    assert "s2_run" in [button.key for button in at.button]
    rendered = _all_markdown(at)
    assert "Intermediate/high risk · Proceed to Stage 2" in rendered
    assert f"{probability:.2%}" in rendered


def test_clear_assessment_resets_inputs_sliders_and_results():
    at = AppTest.from_file(APP, default_timeout=60).run()
    _fill_stage1(at, shape=2, dbil=12.5, cea=8.0, ca125=30.0)
    at.button(key="s1_run").click().run()
    assert "stage1_probability" in at.session_state

    at.button(key="s1_clear").click().run()

    assert "stage1_probability" not in at.session_state
    assert "stage2_probability" not in at.session_state
    assert at.selectbox(key="s1_shape").value is None
    assert at.selectbox(key="s1_shape").proto.set_value is True
    assert at.radio(key="s1_duct").value is None
    assert at.radio(key="s1_duct").proto.set_value is True
    assert at.number_input(key="s1_dbil").value is None
    assert at.number_input(key="s1_dbil").proto.set_value is True
    assert at.slider(key="s1_dbil_slider").value == 0.0
    assert at.slider(key="s1_dbil_slider").proto.set_value is True
    assert at.button(key="s1_run").disabled
    assert at.button(key="s1_run").label == "还差 9 项"


def test_assessment_button_shows_remaining_and_stays_disabled():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    button = at.button(key="s1_run")
    assert button.disabled
    assert button.label == "还差 9 项"
    assert "stage1_probability" not in at.session_state


def test_lab_slider_and_number_input_stay_in_sync():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert at.slider(key="s1_dbil_slider").max == 50.0

    at.slider(key="s1_dbil_slider").set_value(6.8).run()
    assert at.number_input(key="s1_dbil").value == 6.8
    assert at.button(key="s1_run").label == "还差 8 项"

    at.number_input(key="s1_dbil").set_value(12.3).run()
    assert at.slider(key="s1_dbil_slider").value == 12.3


def test_stage1_low_risk_stops_at_node1():
    at = AppTest.from_file(APP, default_timeout=60).run()
    _fill_stage1(
        at,
        shape=0,
        duct=0,
        lesion_enh=0,
        mural_enh=0,
        septal_enh=0,
        pancreatitis=0,
        dbil=3.0,
        cea=1.5,
        ca125=10.0,
    )
    at.button(key="s1_run").click().run()
    assert not at.exception
    p1 = at.session_state["stage1_probability"]
    assert 0.0 <= p1 < STAGE1_THRESHOLD
    assert "s2_run" not in [b.key for b in at.button]
    rendered = _all_markdown(at)
    assert "低危" in rendered
    assert f"{p1:.2%}" in rendered
    assert "31.05%" in rendered

    at.radio(key="ui_language").set_value("English").run()
    rendered_en = _all_markdown(at)
    assert "Low risk" in rendered_en
    assert f"{p1:.2%}" in rendered_en


def test_assessment_full_two_stage_high_risk_flow():
    at = AppTest.from_file(APP, default_timeout=60).run()
    assert not at.exception
    _fill_stage1(at)
    assert any("影像学特征 ✓" in (m.value or "") for m in at.markdown)
    assert not at.button(key="s1_run").disabled
    at.button(key="s1_run").click().run()
    assert not at.exception
    p1 = at.session_state["stage1_probability"]
    assert STAGE1_THRESHOLD <= p1 <= 1.0
    assert "s2_run" in [b.key for b in at.button]
    assert at.button(key="s2_run").label == "还需补充 4 项"
    assert any("从第一阶段自动沿用" in (m.value or "") for m in at.markdown)
    assert any("模型输入 **4/8**" in (m.value or "") for m in at.markdown)
    assert any("查看本次输入" in (e.label or "") for e in at.expander)

    _fill_stage2(at, age=60, diabetes=1, echo=2, margin=2)
    assert not at.button(key="s2_run").disabled
    at.button(key="s2_run").click().run()
    assert not at.exception
    p2 = at.session_state["stage2_probability"]
    assert STAGE2_THRESHOLD <= p2 <= 1.0
    rendered = _all_markdown(at)
    assert "高危" in rendered
    assert f"{p2:.2%}" in rendered
    assert "最大敏感度切点 18.40%" in rendered

    at.radio(key="ui_language").set_value("English").run()
    rendered_en = _all_markdown(at)
    assert "High risk" in rendered_en
    assert "Maximum-sensitivity cut-off 18.40%" in rendered_en


def test_assessment_two_stage_intermediate_risk_flow():
    at = AppTest.from_file(APP, default_timeout=60).run()
    _fill_stage1(
        at,
        shape=0,
        duct=0,
        lesion_enh=0,
        mural_enh=0,
        septal_enh=0,
        pancreatitis=1,
        dbil=20.0,
        cea=15.0,
        ca125=60.0,
    )
    at.button(key="s1_run").click().run()
    p1 = at.session_state["stage1_probability"]
    assert STAGE1_THRESHOLD <= p1 <= 1.0
    assert "s2_run" in [b.key for b in at.button]

    _fill_stage2(at, age=35, diabetes=0, echo=0, margin=0)
    at.button(key="s2_run").click().run()
    p2 = at.session_state["stage2_probability"]
    assert 0.0 <= p2 < STAGE2_THRESHOLD
    rendered = _all_markdown(at)
    assert "中危" in rendered
    assert f"{p2:.2%}" in rendered
    assert "18.40%" in rendered

    at.radio(key="ui_language").set_value("English").run()
    rendered_en = _all_markdown(at)
    assert "Intermediate risk" in rendered_en
    assert f"{p2:.2%}" in rendered_en


def test_stage1_input_change_invalidates_all_results():
    at = AppTest.from_file(APP, default_timeout=60).run()
    _fill_stage1(at)
    at.button(key="s1_run").click().run()
    assert "stage1_probability" in at.session_state
    assert "s2_run" in [b.key for b in at.button]

    at.selectbox(key="s1_shape").set_value(0).run()

    assert "stage1_probability" not in at.session_state
    assert "stage2_probability" not in at.session_state
    assert "s2_run" not in [b.key for b in at.button]


def test_stage2_input_change_invalidates_stage2_result_only():
    at = AppTest.from_file(APP, default_timeout=60).run()
    _fill_stage1(at)
    at.button(key="s1_run").click().run()
    _fill_stage2(at, age=60, diabetes=1, echo=2, margin=2)
    at.button(key="s2_run").click().run()
    assert "stage2_probability" in at.session_state

    at.number_input(key="s2_age").set_value(61).run()

    assert "stage1_probability" in at.session_state
    assert "stage2_probability" not in at.session_state
