"""全局样式：自原单页 app.py 原样迁移，三个页面共用。"""

import streamlit as st

CSS = """
<style>
:root {
    --ink: #18231f;
    --muted: #65716c;
    --line: #dfe6e2;
    --paper: #f5f7f5;
    --surface: #ffffff;
    --accent: #21745b;
    --accent-soft: #e5f0eb;
    --warn: #9a6327;
    --warn-soft: #f6ecdd;
    --danger: #9b4242;
    --danger-soft: #f5e8e7;
}
.stApp {
    background:
        radial-gradient(circle at 92% 3%, rgba(33,116,91,.08), transparent 24rem),
        var(--paper);
    color: var(--ink);
}
html, body, [class*="css"] {
    font-family: "Microsoft YaHei", "PingFang SC", "Noto Sans CJK SC", sans-serif;
}
.block-container {max-width: 1280px; padding: 1.6rem 2.4rem 3.5rem;}
header[data-testid="stHeader"] {background: transparent;}
#MainMenu, footer {visibility: hidden;}
[data-testid="stDeployButton"] {display:none;}
[data-testid="stToolbar"] {display:none;}
h1, h2, h3 {letter-spacing: -.035em; color: var(--ink);}
[data-testid="stForm"] {
    background: rgba(255,255,255,.86);
    border: 1px solid rgba(210,220,215,.95);
    border-radius: 22px;
    padding: 1.35rem 1.45rem 1.1rem;
    box-shadow: 0 18px 50px -38px rgba(32,66,54,.42), inset 0 1px 0 rgba(255,255,255,.8);
}
[data-testid="stForm"] [data-testid="stWidgetLabel"] p {font-weight: 650; color: #27352f;}
[data-baseweb="select"] > div, [data-testid="stNumberInput"] input {
    border-color: var(--line) !important;
    background: #fbfcfb !important;
}
.stButton > button, [data-testid="stFormSubmitButton"] > button {
    border-radius: 11px; min-height: 2.8rem; font-weight: 700;
    transition: transform .18s ease, box-shadow .18s ease, border-color .18s ease;
}
.stButton > button:active, [data-testid="stFormSubmitButton"] > button:active {transform: translateY(1px) scale(.99);}
[data-testid="stFormSubmitButton"] > button[kind="primary"] {
    background: var(--accent); border-color: var(--accent); color: white;
    box-shadow: 0 10px 22px -15px rgba(33,116,91,.8);
}
.brandline {display:flex;align-items:center;gap:.75rem;margin-bottom:1.0rem;color:#50605a;font-size:.82rem;letter-spacing:.1em;text-transform:uppercase;font-weight:750;}
.brandmark {min-width:34px;height:28px;padding:0 .45rem;border-radius:9px;background:var(--accent);display:grid;place-items:center;color:white;font-size:.74rem;letter-spacing:.04em;}
.hero {display:grid;grid-template-columns:minmax(0,1.65fr) minmax(280px,.75fr);gap:2.4rem;align-items:end;padding:1.4rem 0 2rem;border-bottom:1px solid var(--line);}
.eyebrow {display:inline-flex;align-items:center;gap:.5rem;color:var(--accent);font-size:.78rem;letter-spacing:.12em;font-weight:800;text-transform:uppercase;margin-bottom:.9rem;}
.eyebrow:before {content:"";width:22px;height:2px;background:var(--accent);}
.hero h1 {font-size:clamp(2rem,4.2vw,4.2rem);line-height:1.03;margin:0;max-width:760px;font-weight:780;}
.hero h1 span {color:var(--accent);}
.hero p {font-size:1rem;color:var(--muted);line-height:1.75;max-width:680px;margin:1.15rem 0 0;}
.hero-note {border-left:2px solid var(--accent);padding:.2rem 0 .2rem 1rem;color:var(--muted);line-height:1.65;font-size:.9rem;}
.flow {display:grid;grid-template-columns:1fr auto 1fr auto 1fr;gap:.65rem;align-items:center;margin:1.4rem 0 2.2rem;}
.flow-step {padding:1rem 1.1rem;border-top:2px solid var(--line);background:rgba(255,255,255,.48);min-height:90px;}
.flow-step.active {border-color:var(--accent);}
.flow-kicker {font-size:.7rem;letter-spacing:.1em;color:var(--muted);font-weight:800;margin-bottom:.35rem;}
.flow-title {font-size:.96rem;font-weight:760;color:var(--ink);}
.flow-copy {font-size:.78rem;color:var(--muted);margin-top:.25rem;}
.flow-arrow {color:#9aa7a1;font-size:1.25rem;}
.section-label {font-size:.74rem;color:var(--accent);letter-spacing:.11em;text-transform:uppercase;font-weight:800;margin-bottom:.35rem;}
.section-title {font-size:1.65rem;font-weight:760;letter-spacing:-.03em;margin-bottom:.35rem;}
.section-copy {color:var(--muted);font-size:.9rem;line-height:1.65;margin-bottom:1rem;}
.result-shell {border-radius:0;padding:1.25rem 0 1.35rem;border:0;border-top:1px solid #cbd6d0;border-bottom:1px solid var(--line);background:transparent;box-shadow:none;margin-bottom:1.15rem;}
.result-shell + .result-shell {margin-top:1.55rem;}
.result-shell.low,.result-shell.mid,.result-shell.high {border-top:1px solid #cbd6d0;}
.result-shell.low .result-kicker {color:var(--accent);}
.result-shell.mid .result-kicker {color:#7e6039;}
.result-shell.high .result-kicker {color:#874949;}
.result-kicker {font-size:.72rem;letter-spacing:.11em;text-transform:uppercase;color:var(--muted);font-weight:800;}
.result-title {font-size:1.8rem;letter-spacing:-.04em;font-weight:780;margin:.35rem 0 .45rem;}
.result-copy {font-size:.9rem;line-height:1.65;color:var(--muted);}
.prob-row {display:flex;justify-content:space-between;align-items:end;margin-top:1.25rem;font-size:.82rem;color:var(--muted);}
.prob-value {font-family:"Cascadia Code",monospace;font-size:1.45rem;font-weight:760;color:var(--ink);}
.meter {height:8px;background:#e8ece9;border-radius:99px;overflow:hidden;margin-top:.5rem;}
.meter > span {display:block;height:100%;border-radius:inherit;background:var(--accent);}
.meter {position:relative;overflow:visible;}
.meter > i {position:absolute;left:50%;top:-4px;width:2px;height:16px;background:#303c37;border:2px solid var(--surface);box-sizing:content-box;transform:translateX(-50%);}
.meter-scale {display:grid;grid-template-columns:1fr auto 1fr;margin-top:.45rem;font-family:"Cascadia Code",monospace;font-size:.63rem;color:#89958f;}
.meter-scale strong {font-family:inherit;font-weight:650;color:#596660;}
.meter-scale span:last-child {text-align:right;}
.result-shell.mid .meter > span {background:var(--warn);}
.result-shell.high .meter > span {background:var(--danger);}
.model-strip {display:grid;grid-template-columns:1.3fr .7fr .7fr .7fr;gap:0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);margin:2.6rem 0 1.2rem;}
.model-stat {padding:1rem 1.1rem;border-right:1px solid var(--line);}
.model-stat:last-child {border-right:0;}
.stat-label {font-size:.7rem;color:var(--muted);letter-spacing:.08em;text-transform:uppercase;font-weight:750;}
.stat-value {font-family:"Cascadia Code",monospace;font-size:1.12rem;color:var(--ink);font-weight:730;margin-top:.35rem;}
.tiny-note {color:var(--muted);font-size:.78rem;line-height:1.65;}
.footerline {margin-top:2.2rem;padding-top:1rem;border-top:1px solid var(--line);display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:.6rem 1.5rem;color:#64716c;font-size:.78rem;}

/* Clinical workflow layout */
.page-kicker {font-size:.72rem;color:var(--accent);letter-spacing:.12em;font-weight:800;margin-top:.35rem;text-transform:uppercase;}
.page-title {max-width:none;margin:.25rem 0 .35rem;font-size:clamp(2.05rem,3.2vw,3.1rem);line-height:1.04;letter-spacing:-.045em;font-weight:780;white-space:nowrap;color:var(--ink);}
.page-title.english {font-size:clamp(2.05rem,3.2vw,3.1rem);letter-spacing:-.045em;}
.page-copy {max-width:920px;margin:0 0 .65rem;color:var(--muted);font-size:.94rem;line-height:1.58;text-wrap:pretty;}
.research-notice {display:flex;align-items:flex-start;gap:.85rem;max-width:none;margin:.45rem 0 .2rem;padding:.72rem 1rem;background:#edf3f0;border:1px solid #d3e1da;border-left:3px solid var(--accent);border-radius:6px;color:#34433d;font-size:.82rem;line-height:1.5;}
.research-notice strong {flex:0 0 auto;color:var(--accent);font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;padding-top:.1rem;}
.research-notice .notice-body {display:flex;flex-direction:column;gap:.2rem;}
.research-notice .notice-zh {color:#5b6a64;font-size:.78rem;}
.workflow-strip {display:grid;grid-template-columns:minmax(0,1.45fr) minmax(0,.75fr);gap:4rem;margin:1.05rem 0 1.5rem;}
.workflow-track {display:grid;border-top:1px solid var(--line);border-bottom:1px solid var(--line);}
.workflow-data {grid-template-columns:repeat(2,minmax(0,1fr));}
.workflow-outcome {grid-template-columns:1fr;}
.workflow-step {position:relative;display:grid;grid-template-columns:auto 1fr;column-gap:.8rem;row-gap:.15rem;padding:1rem 1.1rem 1.05rem;border-right:1px solid var(--line);color:#8a9691;}
.workflow-track .workflow-step:last-child {border-right:0;}
.workflow-step span {grid-row:1/3;font-family:"Cascadia Code",monospace;font-size:.76rem;font-weight:750;color:#9aa49f;padding-top:.15rem;}
.workflow-step strong {font-size:.92rem;color:#6f7b76;}
.workflow-step small {font-size:.75rem;line-height:1.4;}
.workflow-step.active {background:rgba(229,240,235,.62);box-shadow:inset 0 3px 0 var(--accent);}
.workflow-step.active strong,.workflow-step.active span {color:var(--accent);}
.workflow-step.done strong {color:var(--ink);}
.workflow-step.done span {color:var(--accent);}
.panel-label {font-size:.72rem;color:var(--accent);letter-spacing:.1em;font-weight:800;margin-bottom:.28rem;}
.panel-title {font-size:1.65rem;font-weight:760;letter-spacing:-.035em;color:var(--ink);margin-bottom:.15rem;}
.stage-divider {height:1px;background:var(--line);margin:2.7rem 0 2.3rem;}
.empty-result {min-height:220px;margin-top:.75rem;padding:1.35rem 0 1.45rem;background:transparent;border-top:1px solid #cbd6d0;border-bottom:1px solid var(--line);box-shadow:none;}
.empty-result span {display:block;font-family:"Cascadia Code",monospace;font-size:.74rem;color:var(--accent);margin-bottom:2.5rem;}
.empty-result strong {display:block;font-size:1.3rem;letter-spacing:-.02em;color:var(--ink);}
.empty-result p {max-width:34ch;margin:.55rem 0 0;color:var(--muted);font-size:.86rem;line-height:1.65;}
.prep-list {display:grid;grid-template-columns:repeat(3,1fr);gap:.45rem;margin-top:1.35rem;padding-top:1rem;border-top:1px solid var(--line);}
.prep-list div {min-width:0;}
.prep-list b {display:block;font-family:"Cascadia Code",monospace;font-size:1.15rem;color:var(--ink);font-weight:740;}
.prep-list em {display:block;margin-top:.1rem;color:var(--muted);font-size:.68rem;font-style:normal;line-height:1.35;}
.result-summary {margin-top:.8rem;padding:.85rem 0 .95rem;background:transparent;border-bottom:1px solid var(--line);}
.summary-title {padding-bottom:.7rem;border-bottom:1px solid rgba(200,211,205,.85);font-size:.72rem;letter-spacing:.08em;font-weight:800;color:var(--accent);}
.summary-row {display:grid;grid-template-columns:5.2rem 1fr;gap:.75rem;padding:.63rem 0;border-bottom:1px solid rgba(210,219,214,.72);font-size:.76rem;line-height:1.45;}
.summary-row:last-child {padding-bottom:0;border-bottom:0;}
.summary-row span {color:#7a8680;}
.summary-row strong {font-weight:620;color:#34413b;text-align:right;text-wrap:pretty;}
div[data-testid="stColumn"]:has(.result-column-anchor) {position:sticky;top:1.2rem;align-self:flex-start;}
.interpretation-space {height:2.3rem;}
[data-testid="stExpander"] {border:0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);border-radius:0;background:transparent;}
[data-testid="stExpander"] summary {font-weight:720;color:var(--ink);padding:.4rem 0;}
[data-testid="stProgress"] > div > div {background-color:var(--accent);}
[data-baseweb="select"] > div:focus-within,[data-testid="stNumberInput"] div:focus-within {box-shadow:0 0 0 2px rgba(33,116,91,.18) !important;border-color:var(--accent) !important;}
[data-testid="stNumberInputStepDown"],[data-testid="stNumberInputStepUp"] {display:none;}
.slider-assist-label {display:flex;align-items:center;justify-content:space-between;margin:.42rem 0 -.08rem;font-size:.66rem;color:#7e8a84;}
.slider-assist-label span {font-weight:620;}
.slider-assist-label em {font-family:"Cascadia Code",monospace;font-style:normal;color:#98a29d;white-space:nowrap;flex-shrink:0;margin-left:.5rem;}
[data-testid="stSlider"] {margin-bottom:.3rem;}
[data-testid="stSlider"] [role="slider"] {box-shadow:0 0 0 3px var(--paper);}
[data-testid="stSliderThumbValue"] {display:none;}
.group-heading {display:flex;align-items:center;justify-content:space-between;margin-top:.3rem;}
.group-heading strong {font-size:.94rem;color:var(--ink);font-weight:700;}
.group-heading span {font-family:"Cascadia Code",monospace;font-size:.7rem;color:#8b9791;}
.group-heading.complete strong,.group-heading.complete span {color:var(--accent);}
div[role="radiogroup"] {gap:.45rem;}
div[role="radiogroup"] label {min-width:4.8rem;margin:0 !important;padding:.42rem .85rem;border:1px solid var(--line);border-radius:9px;background:#fbfcfb;transition:background .18s ease,border-color .18s ease,transform .18s ease;}
div[role="radiogroup"] label:hover {border-color:#a8bbb2;background:#f4f8f6;transform:translateY(-1px);}
div[role="radiogroup"] label:has(input:checked) {border-color:var(--accent);background:var(--accent-soft);color:var(--accent);box-shadow:inset 0 0 0 1px rgba(33,116,91,.08);}
.reused-block {margin:.85rem 0 1.1rem;padding:1rem 1.05rem;background:#edf3f0;border-left:3px solid var(--accent);}
.reused-title {display:flex;align-items:center;justify-content:space-between;gap:1rem;margin-bottom:.8rem;font-size:.7rem;letter-spacing:.08em;color:var(--accent);font-weight:800;}
.reused-title em {font-family:"Cascadia Code",monospace;font-size:.62rem;font-style:normal;letter-spacing:0;color:#6f7d77;font-weight:650;}
.reused-grid {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.7rem 1rem;}
.reused-grid div {min-width:0;}
.reused-grid span {display:block;color:#7b8781;font-size:.68rem;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.reused-grid strong {display:block;margin-top:.18rem;color:#324039;font-size:.8rem;font-weight:650;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.supplement-heading {display:flex;align-items:center;justify-content:space-between;margin:1.3rem 0 .8rem;padding-top:1rem;border-top:1px solid var(--line);}
.supplement-heading strong {font-size:.82rem;color:var(--ink);font-weight:720;}
.supplement-heading span {font-family:"Cascadia Code",monospace;font-size:.68rem;color:var(--muted);}
.input-review {padding:.2rem .15rem .6rem;}
.review-group {padding:.65rem 0 .35rem;}
.review-group > b {display:block;margin-bottom:.25rem;font-size:.72rem;letter-spacing:.06em;color:var(--accent);}
.review-row {display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,1fr);gap:.65rem;padding:.45rem 0;border-bottom:1px solid rgba(215,223,219,.75);font-size:.72rem;line-height:1.4;}
.review-row span {color:#707c76;}
.review-row strong {color:#34413b;font-weight:620;text-align:right;overflow-wrap:anywhere;}
div[data-testid="stColumn"]:has(.form-column-anchor) {
    position:sticky;
    top:1.2rem;
    align-self:flex-start;
    max-height:calc(100dvh - 2.4rem);
    overflow-y:auto;
    overscroll-behavior:contain;
    scrollbar-gutter:stable;
    scrollbar-width:thin;
    scrollbar-color:#aebdb6 transparent;
    padding-right:1.35rem;
    border-right:1px solid var(--line);
}
div[data-testid="stColumn"]:has(.form-column-anchor)::-webkit-scrollbar {width:7px;}
div[data-testid="stColumn"]:has(.form-column-anchor)::-webkit-scrollbar-track {background:transparent;}
div[data-testid="stColumn"]:has(.form-column-anchor)::-webkit-scrollbar-thumb {background:#b8c6bf;border-radius:8px;}
div[data-testid="stColumn"]:has(.result-column-anchor) {padding-left:.25rem;}
div[data-testid="stColumn"]:has(.language-switch-anchor) div[role="radiogroup"] {justify-content:flex-end;flex-wrap:nowrap;}
div[data-testid="stColumn"]:has(.language-switch-anchor) div[role="radiogroup"] label {min-width:auto;padding:.36rem .7rem;}
.stButton > button[kind="primary"] {background:var(--accent);border-color:var(--accent);color:white;box-shadow:0 12px 24px -18px rgba(33,116,91,.85);}
.stButton > button:hover {border-color:var(--accent);color:var(--accent);transform:translateY(-1px);}
.stButton > button[kind="primary"]:hover {background:#195f4a;color:white;}
@media (max-width: 768px) {
    .block-container {padding:1.1rem 1rem 3rem;}
    .hero {grid-template-columns:1fr;gap:1.3rem;}
    .flow {grid-template-columns:1fr;}
    .flow-arrow {transform:rotate(90deg);text-align:center;line-height:.5;}
    .model-strip {grid-template-columns:1fr 1fr;}
    .model-stat {border-bottom:1px solid var(--line);}
    .footerline {display:block;}
    .brandline {margin-bottom:1.2rem;}
    .page-title {font-size:2.3rem;white-space:normal;text-wrap:balance;}
    .page-copy {font-size:.92rem;}
    .research-notice {align-items:flex-start;}
    .workflow-strip {grid-template-columns:2fr 1fr;gap:.35rem;margin:1.5rem 0 2rem;}
    .workflow-step {display:block;padding:.75rem .55rem;}
    .workflow-step span,.workflow-step strong,.workflow-step small {display:block;}
    .workflow-step span {margin-bottom:.25rem;}
    .workflow-step small {display:none;}
    .workflow-step strong {font-size:.8rem;}
    .panel-title {font-size:1.45rem;}
    .empty-result {min-height:160px;}
    .reused-grid {grid-template-columns:1fr;}
    div[data-testid="stColumn"]:has(.form-column-anchor) {
        position:static;
        max-height:none;
        overflow:visible;
        padding-right:0;
        border-right:0;
    }
    div[data-testid="stColumn"]:has(.result-column-anchor) {padding-left:0;}
    div[data-testid="stColumn"]:has(.result-column-anchor) {position:static;}
}
@media (min-width:769px) and (max-width:1100px) {
    .page-title.english {white-space:normal;text-wrap:balance;}
}
</style>
"""


def inject_theme() -> None:
    st.markdown(CSS, unsafe_allow_html=True)
