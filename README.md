# PCL-Risk-ML: two-stage risk stratification of pancreatic cystic lesions

**English** | [简体中文](./README.zh-CN.md)

Live application: https://pancreatic-cystic-risk-stratification.streamlit.app/

The output of the model is the guideline-recommended management category (low risk, intermediate risk, high risk), defined by the pathological diagnosis and the corresponding recommendation of the 2018 European evidence-based guideline. It is not the WHO histological or dysplasia grade, and not a disease outcome.

Node 1: low vs intermediate/high risk (LightGBM). Node 2: intermediate vs high risk (random forest).

## Output definition

- **Low risk**: Node 1 predicted probability below the locked Node 1 cut-off (`0.3105`); assessment stops at Node 1.
- **Intermediate risk**: Node 1 predicted probability at or above `0.3105`, and Node 2 predicted probability below the locked Node 2 cut-off (`0.1840`).
- **High risk**: Node 1 predicted probability at or above `0.3105`, and Node 2 predicted probability at or above `0.1840`.

Each stage displays both the predicted probability and the resulting guideline-recommended management category.

## Classification thresholds

All thresholds were derived in the training cohort (n = 231) and locked before the internal (n = 58) and external (n = 106) cohorts were examined; no threshold was recalculated in either validation cohort. The values are identical in all three cohorts:

- Node 1 (low vs intermediate/high): Youden 0.4997; maximum sensitivity 0.3105; maximum specificity 0.5830
- Node 2 (intermediate vs high; 158 training lesions): Youden 0.4036; maximum sensitivity 0.1840; maximum specificity 0.6253

The deployed application applies the maximum-sensitivity cut-offs (0.3105 and 0.1840) and displays both the predicted probability and the resulting category.

## Class encoding

Class 1 denotes the higher-risk category of each node: intermediate/high risk at node 1 and high risk at node 2. This was verified by reloading the serialized models and recomputing the AUC in the training cohort, where the pathological labels are known: 0.981 at node 1 and 0.954 at node 2 (a reversed encoding would have yielded 0.019 and 0.046). A unit test on the deployed application checks this direction.

## Intended use

Investigational use only. Not a medical device; no regulatory clearance; not validated for clinical decision-making.

## Software

Python 3.13.13; Streamlit (application); LightGBM 4.6.0 (node 1); scikit-learn 1.8.0 (random forest, node 2); pandas 3.0.2; NumPy 2.4.3. Model development additionally used XGBoost 3.2.0, SciPy 1.17.1 and statsmodels 0.14.6; descriptive statistics were performed in SPSS 27.0.1.0. R and PyTorch were not used. `requirements.txt` lists only the packages required by the deployed application.

## Scope of the code

This repository hosts the application that implements the two locked models. The scripts for feature selection, model training, evaluation and SHAP analysis operate on the patient-level dataset, which cannot be shared under the terms of the ethics approvals; they are available from the corresponding author and will be deposited here upon acceptance.

## Running locally and testing

```powershell
python -m pip install -r requirements.txt
streamlit run app.py
```

Run the automated test suite (including `class 1` direction verification and end-to-end UI flow tests):

```powershell
python -m pytest tests/ -v
```

## Project structure

- `app.py` — Single-page bilingual (中文 / English) Streamlit application with an above-the-fold investigational-use disclaimer, grouped inputs, field definitions (ⓘ), range reminders, two-stage predicted probability and management category output, variable importance charts, and a runtime environment footer.
- `core/` — Locked model loading and inference (`models.py`), variable dictionary / management category definitions / bilingual copy (`content.py`), and global theme styling (`theme.py`).
- `saved_model-low-vs-intermediate/saved_model/` — Locked Node 1 LightGBM model, scaler, LASSO selector, and feature metadata (9 LASSO-selected features out of 30 candidates).
- `saved_model-intermediate-vs-high/saved_model/` — Locked Node 2 Random Forest model, scaler, LASSO selector, and feature metadata (8 LASSO-selected features out of 30 candidates; 4 carried forward from Node 1 and 4 newly entered).
- `tests/` — `pytest` + Streamlit `AppTest` unit and end-to-end tests (`python -m pytest tests/ -v`).

## Data dictionary

Coded categorical variables (aligned with the modeling data dictionary):

| Variable | Encoding |
| --- | --- |
| `Shape` | 0 Regular / 1 Fairly regular / 2 Slightly irregular / 3 Irregular |
| `Margin` | 0 Clear / 1 Relatively clear / 2 Blurred / 3 Unclear |
| `Ultrasound echo (lesion)` | 0 Anechoic / 1 Isoechoic / 2 Hypoechoic / 3 Mixed echoic |

Continuous variable units and ranges:

- `DBIL`: μmol/L (positive)
- `CEA`: ng/ml (positive)
- `CA125`: ng/mL (positive)
- `Age`: years (`0–100`)

## Streamlit Community Cloud deployment

Entry point: `app.py` at the repository root. Select **Python 3.13** under **Advanced settings** on Streamlit Community Cloud. See [STREAMLIT_CLOUD.md](./STREAMLIT_CLOUD.md) for deployment steps.
