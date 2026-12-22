# PCL-Risk-ML — Streamlit Community Cloud 部署说明

## 仓库与部署包内容

```text
app.py
requirements.txt
README.md
README.zh-CN.md
STREAMLIT_CLOUD.md
.streamlit/config.toml
core/
saved_model-low-vs-intermediate/saved_model/
saved_model-intermediate-vs-high/saved_model/
tests/
```

以上文件涵盖应用运行、锁定模型、依赖声明及单元测试（含 `class 1` 方向校验）。训练脚本、原始患者数据、历史模型和本地缓存不包含在公开仓库中。

## 上传与部署

1. 将目录中全部文件提交到 GitHub 仓库的根目录。
2. 在 GitHub 仓库右侧 **About** 中更新描述为 `PCL-Risk-ML`（两阶段胰腺囊性病灶风险分层研究工具，不含旧模型名及非管理分层表述）。
3. 登录 Streamlit Community Cloud，选择 **Create app**（或对现有应用点击 **Reboot app**）。
4. 选择对应 GitHub 仓库和分支，Main file path 填写 `app.py`。
5. 打开 **Advanced settings**，Python version 选择 **3.13**。
6. 本项目不使用密钥，Secrets 留空即可。
7. 点击 **Deploy**。

## 运行环境

- Python：3.13（参考环境：3.13.13）
- Streamlit：部署应用界面
- LightGBM：4.6.0（第一阶段）
- scikit-learn：1.8.0（第二阶段随机森林）
- pandas：3.0.2
- NumPy：2.4.3
- joblib：模型反序列化

`requirements.txt` 仅列出部署应用所需的 6 个依赖包，不包含 `torch`、`rpy2` 或建模阶段使用的其他统计/机器学习库。本项目没有额外的 Debian 系统依赖，因此不需要 `packages.txt`。

## 部署后检查

1. 打开首页不滚动即可清晰看到英文研究用途免责声明，页面标题为 `PCL-Risk-ML`。
2. 中文与 English 切换正常，结果区均使用管理分层标签（低危 / 中危 / 高危；Low risk / Intermediate risk / High risk）。
3. 第一阶段填写完成后可同时显示预测概率与所属管理分层；预测概率达到 `31.05%` 时进入第二阶段。
4. 第二阶段以 `18.40%` 为高危管理分层切点，并同时显示预测概率与最终管理分层。
5. 修改任一已填写字段后，旧结果会自动撤销。
6. 展开“模型说明与变量重要性”后两张图正常显示，页脚正确标注运行环境（`Python 3.13.13; LightGBM 4.6.0; scikit-learn 1.8.0`）。

如果构建失败，优先查看右侧部署日志，确认 Python 版本为 3.13，并确认两个 `saved_model-*` 目录已完整上传。
