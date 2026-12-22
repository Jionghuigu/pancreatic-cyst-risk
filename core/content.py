"""页面内容数据：应用标识、管理分层定义、变量字典、分组定义、字段判读提示、范围提醒阈值。

所有 feature 字符串必须与模型包 selected_features.pkl 逐字符一致
（注意 "Lesion enhancement " 末尾有一个空格），
tests/test_content.py::test_features_match_model_bundles 会做交叉校验。
"""

APP_NAME = "PCL-Risk-ML"

DISCLAIMER_EN = (
    "This tool is intended for investigational use only. It is not a medical "
    "device, has not been cleared or approved by any regulatory authority, and "
    "is not intended to guide clinical decisions."
)

DISCLAIMER_ZH = (
    "本工具仅供科研用途，非医疗器械，未经任何监管机构批准或认证，不用于指导临床决策。"
)

RUNTIME_ENV = "Python 3.13.13; LightGBM 4.6.0; scikit-learn 1.8.0"

# 2018 欧洲循证指南推荐的管理分层标签（低危 / 中危 / 高危）
MANAGEMENT_CATEGORIES: dict[str, str] = {
    "low": "低危",
    "intermediate": "中危",
    "high": "高危",
    "intermediate_high": "中/高危",
}

MANAGEMENT_CATEGORIES_EN: dict[str, str] = {
    "low": "Low risk",
    "intermediate": "Intermediate risk",
    "high": "High risk",
    "intermediate_high": "Intermediate/high risk",
}

# 分类变量编码字典（已与建模数据字典核对一致）
CODED_OPTIONS: dict[str, dict[int, str]] = {
    "Shape": {0: "规则", 1: "尚规则", 2: "欠规则", 3: "不规则"},
    "Margin": {0: "清", 1: "尚清", 2: "模糊", 3: "不清"},
    "Ultrasound echo (lesion)": {0: "无回声", 1: "等回声", 2: "低回声", 3: "混合回声"},
}

CODED_OPTIONS_EN: dict[str, dict[int, str]] = {
    "Shape": {0: "Regular", 1: "Fairly regular", 2: "Slightly irregular", 3: "Irregular"},
    "Margin": {0: "Clear", 1: "Relatively clear", 2: "Blurred", 3: "Unclear"},
    "Ultrasound echo (lesion)": {0: "Anechoic", 1: "Isoechoic", 2: "Hypoechoic", 3: "Mixed echoic"},
}

# 面向临床用户的展示名称；模型推断仍使用原始英文特征名。
FEATURE_DISPLAY_NAMES: dict[str, str] = {
    "Shape": "病灶形态",
    "Pancreatic duct dilation": "胰管扩张",
    "Lesion enhancement ": "病灶强化",
    "Mural nodule enhancement": "壁结节强化",
    "Septal enhancement": "分隔强化",
    "DBIL": "直接胆红素",
    "Pancreatitis": "胰腺炎",
    "CEA": "CEA",
    "CA125": "CA125",
    "Age": "年龄",
    "Ultrasound echo (lesion)": "病灶超声回声",
    "Margin": "病灶边缘",
    "Diabetes": "糖尿病",
}

FEATURE_DISPLAY_NAMES_EN: dict[str, str] = {
    "Shape": "Lesion shape",
    "Pancreatic duct dilation": "Pancreatic duct dilation",
    "Lesion enhancement ": "Lesion enhancement",
    "Mural nodule enhancement": "Mural nodule enhancement",
    "Septal enhancement": "Septal enhancement",
    "DBIL": "Direct bilirubin",
    "Pancreatitis": "Pancreatitis",
    "CEA": "CEA",
    "CA125": "CA125",
    "Age": "Age",
    "Ultrasound echo (lesion)": "Lesion ultrasound echo",
    "Margin": "Lesion margin",
    "Diabetes": "Diabetes",
}

# 字段级判读提示（widget 的 help 参数，键为 widget key）
FIELD_HELP: dict[str, str] = {
    "s1_shape": "影像下病灶外形：0 规则（圆形/类圆形）；1 尚规则；2 欠规则；3 不规则（分叶、毛刺等）。",
    "s1_duct": "主胰管增宽（通常直径 > 3 mm）记“是”。",
    "s1_lesion_enh": "增强扫描病灶实性成分可见强化记“是”。",
    "s1_mural_enh": "囊壁附壁结节增强期可见强化记“是”；无壁结节记“否”。",
    "s1_septal_enh": "囊内分隔增强扫描可见强化记“是”；无分隔记“否”。",
    "s1_dbil": "直接胆红素，μmol/L，取术前最近一次血清检测值（参考上限约 6.8）。",
    "s1_cea": "癌胚抗原，ng/ml，术前血清检测值（参考上限约 5）。",
    "s1_ca125": "CA125，ng/mL，术前血清检测值。",
    "s1_pancreatitis": "既往胰腺炎病史或本次合并胰腺炎记“是”。",
    "s2_age": "岁，0–100。",
    "s2_diabetes": "既往已诊断糖尿病记“是”。",
    "s2_echo": "以超声报告为准：0 无回声 / 1 等回声 / 2 低回声 / 3 混合回声。",
    "s2_margin": "病灶边缘清晰度：0 清 / 1 尚清 / 2 模糊 / 3 不清。",
}

FIELD_HELP_EN: dict[str, str] = {
    "s1_shape": "Lesion shape on imaging: 0 regular (round/oval); 1 fairly regular; 2 slightly irregular; 3 irregular (e.g. lobulated or spiculated).",
    "s1_duct": "Select Yes when the main pancreatic duct is dilated (usually > 3 mm).",
    "s1_lesion_enh": "Select Yes when enhancement of a solid lesion component is visible on contrast-enhanced imaging.",
    "s1_mural_enh": "Select Yes when an enhancing mural nodule is visible; select No when no mural nodule is present.",
    "s1_septal_enh": "Select Yes when intracystic septal enhancement is visible; select No when no septum is present.",
    "s1_dbil": "Direct bilirubin in μmol/L. Use the most recent preoperative serum result (approximate reference upper limit: 6.8).",
    "s1_cea": "Carcinoembryonic antigen in ng/mL. Use the preoperative serum result (approximate reference upper limit: 5).",
    "s1_ca125": "CA125 in ng/mL. Use the preoperative serum result.",
    "s1_pancreatitis": "Select Yes for a documented history of pancreatitis or concurrent pancreatitis.",
    "s2_age": "Age in years, 0–100.",
    "s2_diabetes": "Select Yes for previously diagnosed diabetes.",
    "s2_echo": "Use the ultrasound report: 0 anechoic / 1 isoechoic / 2 hypoechoic / 3 mixed echoic.",
    "s2_margin": "Lesion margin definition: 0 clear / 1 relatively clear / 2 blurred / 3 unclear.",
}

# kind 取值：coded（分类字典下拉）/ binary（是否下拉）/ number（连续值）/ int（整数）
STAGE1_GROUPS: list[dict] = [
    {
        "title": "影像学特征", "title_en": "Imaging features",
        "caption": "依据增强 CT / MRI 或超声报告判读。", "caption_en": "Assess from contrast-enhanced CT/MRI or ultrasound reports.",
        "fields": [
            {"key": "s1_shape", "feature": "Shape", "label": "形态（Shape）", "label_en": "Lesion shape", "kind": "coded"},
            {"key": "s1_duct", "feature": "Pancreatic duct dilation", "label": "胰管扩张", "label_en": "Pancreatic duct dilation", "kind": "binary"},
            {"key": "s1_lesion_enh", "feature": "Lesion enhancement ", "label": "病灶强化", "label_en": "Lesion enhancement", "kind": "binary"},
            {"key": "s1_mural_enh", "feature": "Mural nodule enhancement", "label": "壁结节强化", "label_en": "Mural nodule enhancement", "kind": "binary"},
            {"key": "s1_septal_enh", "feature": "Septal enhancement", "label": "分隔强化", "label_en": "Septal enhancement", "kind": "binary"},
        ],
    },
    {
        "title": "实验室检查", "title_en": "Laboratory tests",
        "caption": "取术前最近一次血清检测值，注意单位。", "caption_en": "Use the most recent preoperative serum results and check units.",
        "fields": [
            {"key": "s1_dbil", "feature": "DBIL", "label": "直接胆红素 DBIL（μmol/L）", "label_en": "Direct bilirubin DBIL (μmol/L)", "kind": "number", "step": 0.1},
            {"key": "s1_cea", "feature": "CEA", "label": "CEA（ng/ml）", "label_en": "CEA (ng/mL)", "kind": "number", "step": 0.1},
            {"key": "s1_ca125", "feature": "CA125", "label": "CA125（ng/mL）", "label_en": "CA125 (ng/mL)", "kind": "number", "step": 0.1},
        ],
    },
    {
        "title": "病史", "title_en": "Medical history",
        "caption": "依据既往诊断记录。", "caption_en": "Use documented medical history.",
        "fields": [
            {"key": "s1_pancreatitis", "feature": "Pancreatitis", "label": "胰腺炎", "label_en": "Pancreatitis", "kind": "binary"},
        ],
    },
]

# 第二阶段需补充采集的 4 项；另 4 项沿用第一阶段输入（见 REUSED_STAGE2_FEATURES）
STAGE2_GROUPS: list[dict] = [
    {
        "title": "一般情况", "title_en": "General information",
        "caption": "基本信息与既往史。", "caption_en": "Basic information and medical history.",
        "fields": [
            {"key": "s2_age", "feature": "Age", "label": "年龄（岁）", "label_en": "Age (years)", "kind": "int", "max_value": 100},
            {"key": "s2_diabetes", "feature": "Diabetes", "label": "糖尿病", "label_en": "Diabetes", "kind": "binary"},
        ],
    },
    {
        "title": "影像学补充", "title_en": "Additional imaging",
        "caption": "依据超声及增强影像报告判读。", "caption_en": "Assess from ultrasound and contrast-enhanced imaging reports.",
        "fields": [
            {"key": "s2_echo", "feature": "Ultrasound echo (lesion)", "label": "病灶超声回声（Ultrasound echo）", "label_en": "Lesion ultrasound echo", "kind": "coded"},
            {"key": "s2_margin", "feature": "Margin", "label": "边缘（Margin）", "label_en": "Lesion margin", "kind": "coded"},
        ],
    },
]

# (第二阶段特征名, 沿用第一阶段 widget key)
REUSED_STAGE2_FEATURES: list[tuple[str, str]] = [
    ("Shape", "s1_shape"),
    ("Pancreatic duct dilation", "s1_duct"),
    ("Lesion enhancement ", "s1_lesion_enh"),
    ("Mural nodule enhancement", "s1_mural_enh"),
]

# 连续变量范围软提醒阈值：超出仅提示核对，不阻止提交
RANGE_LIMITS: dict[str, float] = {
    "s1_dbil": 500.0,
    "s1_cea": 100.0,
    "s1_ca125": 500.0,
}

# 辅助滑块聚焦常用录入区间；超过该范围仍可在数字框直接输入。
# 这与上方用于极端值核对提醒的 RANGE_LIMITS 不是同一概念。
SLIDER_LIMITS: dict[str, float] = {
    "s1_dbil": 50.0,
    "s1_cea": 50.0,
    "s1_ca125": 500.0,
}

SLIDER_HINTS: dict[str, str] = {
    "s1_dbil": "参考上限约 6.8；超过 50 可直接输入",
    "s1_cea": "参考上限约 5；超过 50 可直接输入",
    "s1_ca125": "超过 500 可直接输入",
}

SLIDER_HINTS_EN: dict[str, str] = {
    "s1_dbil": "Reference upper limit ≈ 6.8; type values above 50",
    "s1_cea": "Reference upper limit ≈ 5; type values above 50",
    "s1_ca125": "Type values above 500 directly",
}
