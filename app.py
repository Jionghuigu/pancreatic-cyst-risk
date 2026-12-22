import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import streamlit as st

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
    SLIDER_HINTS,
    SLIDER_HINTS_EN,
    SLIDER_LIMITS,
    STAGE1_GROUPS,
    STAGE2_GROUPS,
)
from core.models import (
    STAGE1_THRESHOLD,
    STAGE2_THRESHOLD,
    feature_importance_df,
    get_bundles,
    predict_probability,
)
from core.theme import inject_theme

st.set_page_config(
    page_title=APP_NAME,
    page_icon=":material/clinical_notes:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

inject_theme()

LANGUAGE = st.session_state.get("ui_language", "中文")
IS_EN = LANGUAGE == "English"


def tr(zh, en):
    return en if IS_EN else zh


def category_label(key):
    return (MANAGEMENT_CATEGORIES_EN if IS_EN else MANAGEMENT_CATEGORIES)[key]


def field_label(field):
    return field.get("label_en", field["label"]) if IS_EN else field["label"]


def group_title(group):
    return group.get("title_en", group["title"]) if IS_EN else group["title"]


def group_caption(group):
    return group.get("caption_en", group["caption"]) if IS_EN else group["caption"]


def invalidate_stage1():
    """第一阶段输入改变后，撤销所有基于旧输入生成的结果。"""
    st.session_state.pop("stage1_probability", None)
    st.session_state.pop("stage2_probability", None)


def invalidate_stage2():
    """第二阶段输入改变后，仅撤销第二阶段旧结果。"""
    st.session_state.pop("stage2_probability", None)


def change_callback(key):
    return invalidate_stage1 if key.startswith("s1_") else invalidate_stage2


STAGE1_FIELD_KEYS = [field["key"] for group in STAGE1_GROUPS for field in group["fields"]]
STAGE2_FIELD_KEYS = [field["key"] for group in STAGE2_GROUPS for field in group["fields"]]
LOCALIZED_OPTION_KEYS = [
    field["key"]
    for group in STAGE1_GROUPS + STAGE2_GROUPS
    for field in group["fields"]
    if field["kind"] in {"binary", "coded"}
]


def sync_number_to_slider(input_key, slider_max):
    value = st.session_state.get(input_key)
    st.session_state[f"{input_key}_slider"] = min(float(value), float(slider_max)) if value is not None else 0.0
    change_callback(input_key)()


def sync_slider_to_number(input_key):
    st.session_state[input_key] = float(st.session_state[f"{input_key}_slider"])
    change_callback(input_key)()


def sync_widgets_on_language_change():
    """语言切换时重发单选/下拉组件值，确保前端立即同步新语言选项文案与选中态。"""
    for key in LOCALIZED_OPTION_KEYS:
        if key in st.session_state and st.session_state[key] is not None:
            st.session_state[key] = st.session_state[key]


def binary_input(label, key, help_text=None):
    return st.radio(
        label,
        options=[0, 1],
        format_func=lambda value: tr("否", "No") if value == 0 else tr("是", "Yes"),
        index=None,
        horizontal=True,
        key=key,
        help=help_text,
        on_change=change_callback(key),
    )


def coded_input(label, key, feature, help_text=None):
    options = (CODED_OPTIONS_EN if IS_EN else CODED_OPTIONS)[feature]
    return st.selectbox(
        label,
        options=list(options),
        index=None,
        placeholder=tr("请选择", "Select"),
        format_func=lambda value: f"{value} · {options[value]}",
        key=key,
        help=help_text,
        on_change=change_callback(key),
    )


def render_field(field):
    """按字段定义渲染对应组件，返回当前值；连续值附带范围软提醒。"""
    key = field["key"]
    help_text = (FIELD_HELP_EN if IS_EN else FIELD_HELP).get(key)
    label = field_label(field)
    kind = field["kind"]
    if kind == "binary":
        return binary_input(label, key, help_text)
    if kind == "coded":
        return coded_input(label, key, field["feature"], help_text)
    if kind == "int":
        return st.number_input(
            label,
            min_value=0,
            max_value=field.get("max_value", 100),
            value=None,
            step=1,
            placeholder=tr("请输入", "Enter value"),
            key=key,
            help=help_text,
            on_change=change_callback(key),
        )
    slider_max = SLIDER_LIMITS[key]
    value = st.number_input(
        label,
        min_value=0.0,
        value=None,
        step=field.get("step", 0.1),
        placeholder=tr("请输入检测值", "Enter test result"),
        key=key,
        help=help_text,
        on_change=sync_number_to_slider,
        args=(key, slider_max),
    )
    st.markdown(
        f'<div class="slider-assist-label"><span>{(SLIDER_HINTS_EN if IS_EN else SLIDER_HINTS)[key]}</span><em>0–{slider_max:g}</em></div>',
        unsafe_allow_html=True,
    )
    slider_key = f"{key}_slider"
    slider_value = min(float(value), slider_max) if value is not None else 0.0
    slider_options = {}
    if slider_key not in st.session_state:
        slider_options["value"] = slider_value
    st.slider(
        tr(f"{field['label']}滑动辅助", f"{label} slider assist"),
        min_value=0.0,
        max_value=float(slider_max),
        step=float(field.get("step", 0.1)),
        key=slider_key,
        label_visibility="collapsed",
        on_change=sync_slider_to_number,
        args=(key,),
        **slider_options,
    )
    limit = RANGE_LIMITS.get(key)
    if value is not None and limit is not None and value > limit:
        st.warning(
            tr(
                f"{field['label']} 超出常见范围（> {limit:g}），请核对单位或录入是否有误。",
                f"{label} is outside the common range (> {limit:g}). Check the unit and entered value.",
            ),
            icon="⚠️",
        )
    return value


def render_group(group, n_cols=1):
    fields = group["fields"]
    filled = sum(1 for field in fields if st.session_state.get(field["key"]) is not None)
    state = "complete" if filled == len(fields) else ""
    check = " ✓" if state else ""
    st.markdown(
        f'<div class="group-heading {state}"><strong>{group_title(group)}{check}</strong>'
        f'<span>{filled}/{len(fields)}</span></div>',
        unsafe_allow_html=True,
    )
    st.caption(group_caption(group))
    values = {}
    if n_cols == 1:
        for field in fields:
            values[field["feature"]] = render_field(field)
    else:
        cols = st.columns(n_cols, gap="medium")
        for index, field in enumerate(fields):
            with cols[index % n_cols]:
                values[field["feature"]] = render_field(field)
    return values


def missing_by_group(groups):
    result = {}
    for group in groups:
        labels = [field_label(f) for f in group["fields"] if st.session_state.get(f["key"]) is None]
        if labels:
            result[group_title(group)] = labels
    return result


def show_missing(missing):
    if IS_EN:
        detail = "; ".join(f"{title}: {', '.join(labels)}" for title, labels in missing.items())
    else:
        detail = "；".join(f"{title}（{'、'.join(labels)}）" for title, labels in missing.items())
    st.error(tr(f"存在未填项 — {detail}", f"Missing required fields — {detail}"))


def progress_line(groups, carried_count=0, total_count=None):
    fields = [f for g in groups for f in g["fields"]]
    filled = carried_count + sum(1 for f in fields if st.session_state.get(f["key"]) is not None)
    total = total_count or (carried_count + len(fields))
    st.markdown(tr(f"模型输入 **{filled}/{total}**", f"Model inputs **{filled}/{total}**"))
    st.progress(filled / total)


def threshold_text(threshold):
    return f"{threshold:.2%}"


def result_panel(level, kicker, title, copy, probability, probability_label, threshold):
    threshold_label = threshold_text(threshold)
    cutoff_text = tr(f"最大敏感度切点 {threshold_label}", f"Maximum-sensitivity cut-off {threshold_label}")
    st.markdown(
        f"""
        <div class="result-shell {level}">
            <div class="result-kicker">{kicker}</div>
            <div class="result-title">{title}</div>
            <div class="result-copy">{copy}</div>
            <div class="prob-row"><span>{probability_label}</span><span class="prob-value">{probability:.2%}</span></div>
            <div class="meter"><span style="width:{probability * 100:.2f}%"></span><i style="left:{threshold * 100:.6f}%" title="{cutoff_text}"></i></div>
            <div class="meter-scale"><span>0</span><strong>{cutoff_text}</strong><span>100%</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def result_summary(title, items):
    rows = "".join(
        f'<div class="summary-row"><span>{label}</span><strong>{value}</strong></div>'
        for label, value in items
    )
    st.markdown(
        f'<div class="result-summary"><div class="summary-title">{title}</div>{rows}</div>',
        unsafe_allow_html=True,
    )


def reset_assessment():
    """显式将第一阶段组件设为初始空值并重置滑块，确保前端 DOM 同步清空。"""
    for key in STAGE1_FIELD_KEYS:
        st.session_state[key] = None
    for key in SLIDER_LIMITS:
        st.session_state[f"{key}_slider"] = 0.0
    for key in STAGE2_FIELD_KEYS:
        st.session_state.pop(key, None)
    st.session_state.pop("stage1_probability", None)
    st.session_state.pop("stage2_probability", None)


def workflow_strip(stage1_probability, stage2_probability):
    if stage1_probability is None:
        states = ("active", "muted", "muted")
    elif stage1_probability < STAGE1_THRESHOLD:
        states = ("done", "muted", "active")
    elif stage2_probability is None:
        states = ("done", "active", "muted")
    else:
        states = ("done", "done", "active")

    items = [
        ("01", tr("初筛", "Screening"), tr("完成 9 项基础变量", "Complete 9 baseline variables")),
        ("02", tr("精细分层", "Refinement"), tr("8 项变量，4 项自动沿用", "8 variables, 4 carried forward")),
        ("03", tr("结果", "Result"), tr("输出管理分层（低/中/高危）", "Assign management category")),
    ]
    cards = [
        f'<div class="workflow-step {state}"><span>{number}</span><strong>{title}</strong><small>{copy}</small></div>'
        for state, (number, title, copy) in zip(states, items)
    ]
    st.markdown(
        '<div class="workflow-strip">'
        f'<div class="workflow-track workflow-data">{"".join(cards[:2])}</div>'
        f'<div class="workflow-track workflow-outcome">{cards[2]}</div>'
        '</div>',
        unsafe_allow_html=True,
    )


def localized_importance(bundle):
    df = feature_importance_df(bundle).copy()
    names = FEATURE_DISPLAY_NAMES_EN if IS_EN else FEATURE_DISPLAY_NAMES
    df["变量"] = df["变量"].map(names).fillna(df["变量"])
    if IS_EN:
        df = df.rename(columns={"变量": "Variable", "重要性": "Importance"})
    return df


def display_value(field, value):
    if value is None:
        return tr("未填写", "Not entered")
    if field["kind"] == "binary":
        return tr("是", "Yes") if value == 1 else tr("否", "No")
    if field["kind"] == "coded":
        options = CODED_OPTIONS_EN if IS_EN else CODED_OPTIONS
        return f"{value} · {options[field['feature']][value]}"
    if field["kind"] == "int":
        return str(int(value))
    return f"{float(value):g}"


def render_reused_values():
    reused_fields = {
        field["key"]: field
        for group in STAGE1_GROUPS
        for field in group["fields"]
        if field["key"] in {key for _, key in REUSED_STAGE2_FEATURES}
    }
    cells = "".join(
        f'<div><span>{field_label(reused_fields[key])}</span>'
        f'<strong>{display_value(reused_fields[key], st.session_state.get(key))}</strong></div>'
        for _, key in REUSED_STAGE2_FEATURES
    )
    st.markdown(
        f'<div class="reused-block"><div class="reused-title"><span>{tr("从第一阶段自动沿用", "Carried forward from Stage 1")}</span>'
        f'<em>{tr("4 项 · 只读", "4 values · Read only")}</em></div>'
        f'<div class="reused-grid">{cells}</div></div>',
        unsafe_allow_html=True,
    )


def render_input_review(groups):
    sections = []
    for group in groups:
        rows = "".join(
            f'<div class="review-row"><span>{field_label(field)}</span>'
            f'<strong>{display_value(field, st.session_state.get(field["key"]))}</strong></div>'
            for field in group["fields"]
        )
        sections.append(f'<div class="review-group"><b>{group_title(group)}</b>{rows}</div>')
    with st.expander(tr("查看本次输入", "Review entered values"), expanded=False):
        st.markdown(f'<div class="input-review">{"".join(sections)}</div>', unsafe_allow_html=True)


try:
    stage1_bundle, stage2_bundle = get_bundles()
except Exception as exc:
    st.error(tr(f"模型加载失败：{exc}", f"Model loading failed: {exc}"))
    st.stop()

brand_col, language_col = st.columns([4, 1.5], vertical_alignment="center")
with brand_col:
    st.markdown(
        f'<div class="brandline"><span class="brandmark">PCL</span>'
        f'<span>{APP_NAME} · {tr("胰腺囊性病灶两阶段风险分层", "Two-stage risk stratification of pancreatic cystic lesions")}</span></div>',
        unsafe_allow_html=True,
    )
with language_col:
    st.markdown('<div class="language-switch-anchor"></div>', unsafe_allow_html=True)
    st.radio(
        "Language / 语言",
        options=["中文", "English"],
        horizontal=True,
        key="ui_language",
        label_visibility="collapsed",
        on_change=sync_widgets_on_language_change,
    )

st.markdown(
    f'<div class="page-kicker">{tr("指南推荐的管理分层", "Guideline-recommended management category")}</div>'
    f'<div class="page-title{" english" if IS_EN else ""}">{APP_NAME}</div>'
    f'<div class="page-copy">{tr("面向胰腺囊性病灶的两阶段管理分层模型（低危 / 中危 / 高危），基于 2018 欧洲循证指南管理分类定义。", "Two-stage risk stratification of pancreatic cystic lesions into guideline-recommended management categories (low risk, intermediate risk, high risk) based on the 2018 European evidence-based guideline.")}</div>',
    unsafe_allow_html=True,
)

notice_zh = "" if IS_EN else f'<span class="notice-zh">{DISCLAIMER_ZH}</span>'
st.markdown(
    f'<div class="research-notice">'
    f'<strong>{tr("研究用途声明 · Investigational use only", "Investigational use only")}</strong>'
    f'<div class="notice-body"><span>{DISCLAIMER_EN}</span>{notice_zh}</div>'
    f'</div>',
    unsafe_allow_html=True,
)

stage1_probability = st.session_state.get("stage1_probability")
stage2_probability = st.session_state.get("stage2_probability")
workflow_strip(stage1_probability, stage2_probability)

form_col, result_col = st.columns([1.45, 0.75], gap="large")

with form_col:
    st.markdown('<div class="form-column-anchor"></div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="panel-label">{tr("患者资料", "Patient data")}</div>'
        f'<div class="panel-title">{tr("第一阶段 · 初筛", "Stage 1 · Screening")}</div>',
        unsafe_allow_html=True,
    )
    st.caption(
        tr(
            "请完成全部 9 项。ⓘ 中提供字段判读说明；连续变量请注意检测单位。",
            "Complete all 9 fields. Use ⓘ for definitions and verify units for continuous variables.",
        )
    )
    progress_line(STAGE1_GROUPS)

    stage1_values = {}
    for group in STAGE1_GROUPS:
        stage1_values.update(render_group(group, n_cols=2))

    stage1_remaining = sum(value is None for value in stage1_values.values())

    run_col, clear_col = st.columns([1.5, 1])
    with run_col:
        stage1_label = (
            tr("运行第一阶段", "Run Stage 1")
            if stage1_remaining == 0
            else tr(f"还差 {stage1_remaining} 项", f"{stage1_remaining} fields remaining")
        )
        stage1_submit = st.button(
            stage1_label,
            type="primary",
            width="stretch",
            key="s1_run",
            disabled=stage1_remaining > 0,
        )
    with clear_col:
        st.button(tr("清空本次评估", "Clear assessment"), width="stretch", key="s1_clear", on_click=reset_assessment)

    if stage1_submit:
        missing = missing_by_group(STAGE1_GROUPS)
        if missing:
            show_missing(missing)
        else:
            st.session_state.stage1_probability = predict_probability(stage1_bundle, stage1_values)
            st.session_state.pop("stage2_probability", None)
            st.rerun()

    if stage1_probability is not None and stage1_probability >= STAGE1_THRESHOLD:
        st.markdown(
            f'<div class="stage-divider"></div><div class="panel-label">{tr("补充资料", "Additional data")}</div>'
            f'<div class="panel-title">{tr("第二阶段 · 精细分层", "Stage 2 · Refined stratification")}</div>',
            unsafe_allow_html=True,
        )
        st.caption(
            tr(
                "第二阶段模型共使用 8 项资料：以下 4 项已从第一阶段自动沿用且无需重复填写，再补充 4 项即可完成评估。",
                "Stage 2 uses 8 inputs. Four values are carried forward from Stage 1 and do not need to be entered again; complete the remaining four below.",
            )
        )
        progress_line(STAGE2_GROUPS, carried_count=len(REUSED_STAGE2_FEATURES), total_count=8)
        render_reused_values()
        st.markdown(
            f'<div class="supplement-heading"><strong>{tr("需要补充填写", "Values to complete")}</strong>'
            f'<span>{tr("4 项", "4 values")}</span></div>',
            unsafe_allow_html=True,
        )
        stage2_values = {}
        for group in STAGE2_GROUPS:
            stage2_values.update(render_group(group, n_cols=2))
        stage2_remaining = sum(value is None for value in stage2_values.values())
        stage2_label = (
            tr("完成精细分层", "Complete refined stratification")
            if stage2_remaining == 0
            else tr(f"还需补充 {stage2_remaining} 项", f"{stage2_remaining} values to complete")
        )
        stage2_submit = st.button(
            stage2_label,
            type="primary",
            width="stretch",
            key="s2_run",
            disabled=stage2_remaining > 0,
        )

        if stage2_submit:
            missing = missing_by_group(STAGE2_GROUPS)
            if missing:
                show_missing(missing)
            else:
                for feature, s1_key in REUSED_STAGE2_FEATURES:
                    stage2_values[feature] = st.session_state[s1_key]
                st.session_state.stage2_probability = predict_probability(stage2_bundle, stage2_values)
                st.rerun()

with result_col:
    st.markdown('<div class="result-column-anchor"></div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="panel-label">{tr("评估状态", "Assessment status")}</div>'
        f'<div class="panel-title">{tr("本次结果", "Current result")}</div>',
        unsafe_allow_html=True,
    )
    st.caption(tr("修改任何已填字段后，相关旧结果会自动撤销。", "Changing an entered value automatically invalidates related results."))

if stage1_probability is None:
    with result_col:
        st.markdown(
            f'<div class="empty-result"><span>01</span><strong>{tr("等待初筛资料", "Awaiting screening data")}</strong>'
            f'<p>{tr("完成左侧 9 项后运行第一阶段。系统会在这里显示预测概率、所属管理分层和下一步。", "Complete the 9 fields on the left and run Stage 1. Predicted probability, management category, and the next step will appear here.")}</p>'
            f'<div class="prep-list"><div><b>5</b><em>{tr("影像学特征", "Imaging features")}</em></div>'
            f'<div><b>3</b><em>{tr("实验室指标", "Laboratory tests")}</em></div><div><b>1</b><em>{tr("病史信息", "Medical history")}</em></div></div></div>',
            unsafe_allow_html=True,
        )
        result_summary(
            tr("结果如何形成", "How the result is generated"),
            [
                (tr("第一阶段", "Stage 1"), tr("低危 vs 中/高危", "Low vs intermediate/high risk")),
                (tr("分流切点", "Cut-off rule"), tr(f"预测概率 ≥ 最大敏感度切点 {threshold_text(STAGE1_THRESHOLD)}", f"Predicted probability ≥ maximum-sensitivity cut-off {threshold_text(STAGE1_THRESHOLD)}")),
                (tr("输出定义", "Output"), tr("指南推荐的管理分层（低危 / 中危 / 高危）", "Guideline-recommended management category")),
                (tr("结果状态", "Status"), tr("尚未计算", "Not calculated")),
            ],
        )
elif stage1_probability < STAGE1_THRESHOLD:
    with result_col:
        low_category = category_label("low")
        result_panel(
            "low",
            tr("管理分层结果", "Management category"),
            low_category,
            tr(
                "第一阶段预测概率低于最大敏感度切点，当前归入低危管理分层，无需进入第二阶段。本结果仅供科研参考。",
                "Stage 1 predicted probability is below the maximum-sensitivity cut-off; assigned to the low-risk management category (Stage 2 not required). For investigational use only.",
            ),
            stage1_probability,
            tr("中/高危预测概率", "Predicted probability (intermediate/high risk)"),
            STAGE1_THRESHOLD,
        )
        result_summary(
            tr("评估摘要", "Assessment summary"),
            [
                (tr("所属管理分层", "Management category"), low_category),
                (tr("预测概率", "Predicted probability"), f"{stage1_probability:.2%}"),
                (tr("判定依据", "Decision basis"), f"{stage1_probability:.2%} < {threshold_text(STAGE1_THRESHOLD)}"),
                (tr("流程进度", "Progress"), tr("第一阶段已完成", "Stage 1 completed")),
            ],
        )
else:
    with result_col:
        result_panel(
            "mid",
            tr("第一阶段结果", "Stage 1 result"),
            tr("中/高危 · 进入第二阶段", "Intermediate/high risk · Proceed to Stage 2"),
            tr(
                "第一阶段预测概率达到最大敏感度切点。第二阶段将自动沿用 4 项已填资料，再补充 4 项即可区分中危与高危管理分层。",
                "Stage 1 predicted probability reached the maximum-sensitivity cut-off. Stage 2 carries forward 4 entered values; complete 4 additional values to distinguish intermediate vs high risk.",
            ),
            stage1_probability,
            tr("中/高危预测概率", "Predicted probability (intermediate/high risk)"),
            STAGE1_THRESHOLD,
        )
        if stage2_probability is not None:
            if stage2_probability >= STAGE2_THRESHOLD:
                final_category = category_label("high")
                result_panel(
                    "high",
                    tr("最终管理分层", "Final management category"),
                    final_category,
                    tr(
                        "第二阶段预测概率达到高危最大敏感度切点，当前归入高危管理分层。本结果仅供科研参考，不用于指导临床决策。",
                        "Stage 2 predicted probability reached the maximum-sensitivity cut-off; assigned to the high-risk management category. For investigational use only; not intended to guide clinical decisions.",
                    ),
                    stage2_probability,
                    tr("高危预测概率", "Predicted probability (high risk)"),
                    STAGE2_THRESHOLD,
                )
                final_relation = f"{stage2_probability:.2%} ≥ {threshold_text(STAGE2_THRESHOLD)}"
            else:
                final_category = category_label("intermediate")
                result_panel(
                    "mid",
                    tr("最终管理分层", "Final management category"),
                    final_category,
                    tr(
                        "第二阶段预测概率低于高危最大敏感度切点，当前归入中危管理分层。本结果仅供科研参考，不用于指导临床决策。",
                        "Stage 2 predicted probability is below the maximum-sensitivity cut-off; assigned to the intermediate-risk management category. For investigational use only; not intended to guide clinical decisions.",
                    ),
                    stage2_probability,
                    tr("高危预测概率", "Predicted probability (high risk)"),
                    STAGE2_THRESHOLD,
                )
                final_relation = f"{stage2_probability:.2%} < {threshold_text(STAGE2_THRESHOLD)}"
            result_summary(
                tr("最终摘要", "Final summary"),
                [
                    (tr("最终管理分层", "Final management category"), final_category),
                    (tr("第二阶段预测概率", "Stage 2 predicted probability"), f"{stage2_probability:.2%}"),
                    (tr("判定依据", "Decision basis"), final_relation),
                    (tr("第一阶段预测概率", "Stage 1 predicted probability"), f"{stage1_probability:.2%} (≥ {threshold_text(STAGE1_THRESHOLD)})"),
                    (tr("流程进度", "Progress"), tr("两阶段已完成", "Both stages completed")),
                ],
            )
        else:
            result_summary(
                tr("待完成项目", "Pending items"),
                [
                    (tr("当前管理分层", "Current category"), tr("中/高危（待第二阶段细分）", "Intermediate/high risk (pending Stage 2)")),
                    (tr("第一阶段预测概率", "Stage 1 predicted probability"), f"{stage1_probability:.2%}"),
                    (tr("判定依据", "Decision basis"), f"{stage1_probability:.2%} ≥ {threshold_text(STAGE1_THRESHOLD)}"),
                    (tr("已自动沿用", "Carried forward"), tr("形态、胰管扩张、病灶强化、壁结节强化", "Shape, duct dilation, lesion enhancement, and mural nodule enhancement")),
                    (tr("需要补充", "Required fields"), tr("年龄、糖尿病、回声、边缘", "Age, diabetes, echo, and margin")),
                    (tr("下一步", "Next step"), tr("完成第二阶段精细分层", "Complete Stage 2 refined stratification")),
                ],
            )

if stage1_probability is not None:
    with result_col:
        review_groups = STAGE1_GROUPS + (STAGE2_GROUPS if stage2_probability is not None else [])
        render_input_review(review_groups)

st.markdown('<div class="interpretation-space"></div>', unsafe_allow_html=True)
with st.expander(tr("模型说明与变量重要性", "Model information and variable importance"), expanded=False):
    st.caption(
        tr(
            f"两个结点的最大敏感度切点（{threshold_text(STAGE1_THRESHOLD)} 与 {threshold_text(STAGE2_THRESHOLD)}）均由训练队列（n=231）导出并锁定，不在验证队列重算；类别 1 表示各结点的较高风险管理分层（第一阶段为中/高危，第二阶段为高危）。变量重要性仅限同一模型内部比较，不代表因果关系或风险方向。",
            f"Maximum-sensitivity cut-offs ({threshold_text(STAGE1_THRESHOLD)} and {threshold_text(STAGE2_THRESHOLD)}) were derived in the training cohort (n=231) and locked without recalculation in validation cohorts. Class 1 denotes the higher-risk management category at each node (Node 1: intermediate/high risk; Node 2: high risk). Importance reflects relative contribution within each model only.",
        )
    )
    imp_left, imp_right = st.columns(2, gap="large")
    with imp_left:
        st.markdown(tr("**第一阶段 · LightGBM（9 变量）**", "**Stage 1 · LightGBM (9 variables)**"))
        st.bar_chart(
            localized_importance(stage1_bundle),
            x="Variable" if IS_EN else "变量",
            y="Importance" if IS_EN else "重要性",
            horizontal=True,
            height=340,
            color="#21745b",
        )
    with imp_right:
        st.markdown(tr("**第二阶段 · Random Forest（8 变量）**", "**Stage 2 · Random Forest (8 variables)**"))
        st.bar_chart(
            localized_importance(stage2_bundle),
            x="Variable" if IS_EN else "变量",
            y="Importance" if IS_EN else "重要性",
            horizontal=True,
            height=340,
            color="#21745b",
        )

st.markdown(
    f'<div class="footerline">'
    f'<span><strong>{APP_NAME}</strong> · {tr("仅限科研用途", "Investigational use only")}</span>'
    f'<span>{tr("运行环境", "Runtime environment")}: {RUNTIME_ENV}</span>'
    f'</div>',
    unsafe_allow_html=True,
)
