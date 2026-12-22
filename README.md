# PCL-Risk-ML: two-stage risk stratification of pancreatic cystic lesions

The output of the model is the guideline-recommended management category (low risk, intermediate risk, high risk), defined by the pathological diagnosis and the corresponding recommendation of the 2018 European evidence-based guideline. It is not the WHO histological or dysplasia grade, and not a disease outcome.

Node 1: low vs intermediate/high risk (LightGBM). Node 2: intermediate vs high risk (random forest).

> 中文简介：**PCL-Risk-ML** 面向胰腺囊性病灶的两阶段机器学习风险分层。模型输出为依据 2018 年欧洲循证指南推荐的**管理分层**（低危 / 中危 / 高危），而非 WHO 病理组织学或异型增生分类，亦非疾病结局。
>
> - 第一阶段（Node 1）：低危 vs 中/高危，LightGBM，30 个候选变量经 LASSO 保留 9 个。
> - 第二阶段（Node 2）：中危 vs 高危，Random Forest，30 个候选变量经 LASSO 保留 8 个（4 项自第一阶段自动沿用并只读展示，4 项补充录入）。

## Output definition

- **Low risk / 低危**: Node 1 predicted probability below the locked Node 1 cut-off (`0.3105`); assessment stops at Node 1.
- **Intermediate risk / 中危**: Node 1 predicted probability at or above `0.3105`, and Node 2 predicted probability below the locked Node 2 cut-off (`0.1840`).
- **High risk / 高危**: Node 1 predicted probability at or above `0.3105`, and Node 2 predicted probability at or above `0.1840`.

Each classification step outputs both the predicted probability and the resulting guideline-recommended management category.

## Classification thresholds

All thresholds were derived in the training cohort (n = 231) and locked before the internal (n = 58) and external (n = 106) cohorts were examined; no threshold was recalculated in either validation cohort. The values are identical in all three cohorts:

- Node 1 (low vs intermediate/high): Youden 0.4997; maximum sensitivity 0.3105; maximum specificity 0.5830
- Node 2 (intermediate vs high; 158 training lesions): Youden 0.4036; maximum sensitivity 0.1840; maximum specificity 0.6253

The deployed application applies the maximum-sensitivity cut-offs (0.3105 and 0.1840) and displays both the predicted probability and the resulting category.

> 中文说明：上述全部切点均在训练队列（n = 231；第二阶段训练病灶 158 例）中导出并在查看内部验证队列（n = 58）与外部验证队列（n = 106）之前锁定，未在任何验证队列中重新计算。在线应用采用最大敏感度切点（第一阶段 `31.05%`，第二阶段 `18.40%`），并同时展示预测概率与所属管理分层。

## Class encoding

Class 1 denotes the higher-risk category of each node: intermediate/high risk at node 1 and high risk at node 2. This was verified by reloading the serialized models and recomputing the AUC in the training cohort, where the pathological labels are known: 0.981 at node 1 and 0.954 at node 2 (a reversed encoding would have yielded 0.019 and 0.046). A unit test on the deployed application checks this direction.

> 中文说明：两套二分类模型的类别 `1` 均对应较高风险管理分层（第一阶段为中/高危，第二阶段为高危）。通过重新载入序列化模型并在带有病理标签的训练队列中复算 AUC 已确认编码方向无误（第一阶段 0.981，第二阶段 0.954；若方向反转将为 0.019 与 0.046），且本仓库的单元测试对该方向进行持续断言校验。

## Intended use

Investigational use only. Not a medical device; no regulatory clearance; not validated for clinical decision-making.

> 中文说明：本工具仅供科研用途，非医疗器械，未经任何监管机构批准或认证，未针对临床决策进行验证，不用于指导临床决策。

## Software

Python 3.13.13; Streamlit (application); LightGBM 4.6.0 (node 1); scikit-learn 1.8.0 (random forest, node 2); pandas 3.0.2; NumPy 2.4.3. Model development additionally used XGBoost 3.2.0, SciPy 1.17.1 and statsmodels 0.14.6; descriptive statistics were performed in SPSS 27.0.1.0. R and PyTorch were not used. `requirements.txt` lists only the packages required by the deployed application.

> 中文说明：在线应用运行环境为 Python 3.13.13、Streamlit、LightGBM 4.6.0（第一阶段）、scikit-learn 1.8.0（第二阶段随机森林）、pandas 3.0.2 与 NumPy 2.4.3。模型开发阶段另使用 XGBoost 3.2.0、SciPy 1.17.1 与 statsmodels 0.14.6，描述性统计使用 SPSS 27.0.1.0；全程未使用 R 与 PyTorch。`requirements.txt` 仅列出部署应用所需的依赖包。

## Scope of the code

This repository hosts the application that implements the two locked models. The scripts for feature selection, model training, evaluation and SHAP analysis operate on the patient-level dataset, which cannot be shared under the terms of the ethics approvals; they are available from the corresponding author and will be deposited here upon acceptance.

> 中文说明：本仓库托管实现了两套锁定模型的在线应用代码。特征筛选、模型训练、评估与 SHAP 分析脚本直接运行于患者级数据集，受伦理审批条款限制无法公开共享；相关脚本可向通讯作者索取，并将在论文接收后存放于本仓库。

## Running locally and testing / 本地运行与测试

```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```

Run the automated test suite (including `class 1` direction verification and UI flow checks):

```powershell
python -m pytest tests/ -v
```

## Project structure / 项目结构

- `app.py` — Single-page bilingual (中文 / English) Streamlit application with above-the-fold investigational-use disclaimer, grouped inputs, field definitions (ⓘ), range reminders, two-stage probability and management category display, variable importance charts, and runtime environment footer.
- `core/` — Locked model loading and inference (`models.py`), variable dictionary / management category labels / bilingual copy (`content.py`), and global theme styles (`theme.py`).
- `saved_model-low-vs-intermediate/saved_model/` — Locked Node 1 LightGBM model, scaler, LASSO selector, and feature metadata.
- `saved_model-intermediate-vs-high/saved_model/` — Locked Node 2 Random Forest model, scaler, LASSO selector, and feature metadata.
- `tests/` — `pytest` + Streamlit `AppTest` unit and end-to-end tests (`python -m pytest tests/ -v`).

## Data dictionary / 变量编码与单位

Coded categorical variables (aligned with the modeling data dictionary):

| Variable | Encoding (EN) | 编码（中文） |
| --- | --- | --- |
| `Shape` | 0 Regular / 1 Fairly regular / 2 Slightly irregular / 3 Irregular | 0 规则 / 1 尚规则 / 2 欠规则 / 3 不规则 |
| `Margin` | 0 Clear / 1 Relatively clear / 2 Blurred / 3 Unclear | 0 清 / 1 尚清 / 2 模糊 / 3 不清 |
| `Ultrasound echo (lesion)` | 0 Anechoic / 1 Isoechoic / 2 Hypoechoic / 3 Mixed echoic | 0 无回声 / 1 等回声 / 2 低回声 / 3 混合回声 |

Continuous variable units and ranges / 连续变量单位与范围：

- `DBIL`: μmol/L (positive / 正数)
- `CEA`: ng/ml (positive / 正数)
- `CA125`: ng/mL (positive / 正数)
- `Age`: years / 岁 (`0–100`)

## Streamlit Community Cloud deployment / 云端部署

Entry point: `app.py` at the repository root. Select **Python 3.13** under **Advanced settings** on Streamlit Community Cloud. See `STREAMLIT_CLOUD.md` for step-by-step instructions.
