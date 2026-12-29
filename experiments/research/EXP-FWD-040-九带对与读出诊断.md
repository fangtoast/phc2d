---
title: EXP-FWD-040 九带对与读出诊断
summary: 在原验证集复算两类漏判，区分几何预测和读出空间的影响。
page_type: research_experiment
status: draft
audience: 正向建模与数据研究者
owner: 正向模型负责人
last_reviewed: 2026-12-12
reading_time: 3 minutes
primary_layer: L3
---

# EXP-FWD-040 九带对与读出诊断

**先验证冻结的 Global–Local 是否复现既有开隙错误，再检查低秩读出。** 结果用于选取下一轮机制对照。属于既有验证集上的事后诊断。

| 范围 | 固定内容 |
|---|---|
| 基线 | EXP-FWD-020，K5 Binary、kernel3、seed 0。校验权重、K5 HDF5、输入、波矢、训练归一化器、划分与既有预测文件。 |
| 数据 | 二维正方晶格 TE，介电值 1 和 8.9，r64 材料面积分数。训练 8,000 行仅用于标准化和 PCA。验证 1,000 行用于推理和重构。测试仅核对划分标识，禁止读取测试标签。 |
| 判定 | 对每个晶胞每个相邻带对独立取上带最小值减下带最大值，大于零为开隙。另问 B4–B5 是否严格覆盖 0.57。真位置取 NumPy 首个极值，同时检查容差内并列位置。 |
| 验收 | 重放与 039 原始预测、038 带边差至多 2e-6。逐行核对索引。复现配置中的九对合计、B4–B5、覆盖计数以及 1233 漏判、436 误报。哈希、数值、计数或位置分解不符则停止进入 041。 |
| 评价 | 每对混淆、精确率、召回率、F1、窄隙分层、上下带边、中心、宽度、目标裕量、全谱 MSE/MAE、B2–B10 MRE、尾部误差。热态单晶胞计时含传入传出，批吞吐另计。 |
| 表达诊断 | 在标准化频谱空间投影到含 LayerNorm 中心化的原仿射空间。用训练谱拟合同秩及 128、256 阶 PCA。逐例记录哪些原始误判仍然存在。验证真谱用于求投影系数，不作为正向预测成绩。 |

[冻结配置](../../configs/research/exp_fwd_040_band_pairs.yaml) · [重构计划](../../docs/forward/planning/正向模型重构计划.md) · [相邻带对定义](../../docs/forward/planning/正向模型重构计划.md#objective)

在 WSL Ubuntu 的 `meep_env` 运行 `PYTHONPATH=src python -m phc2d.workflows.forward.band_diagnostics.readout_space --config configs/research/exp_fwd_040_band_pairs.yaml`。单卡本地 RTX 5090，预算 10 分钟，单次冻结推理和 CPU 投影，不训练、不新算 MPB。保存标准运行文件、逐例频谱和索引、带边、PR 曲线及正反例图。物理有效性限于相同的 81 个采样点。
