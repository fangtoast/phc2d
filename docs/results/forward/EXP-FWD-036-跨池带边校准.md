---
title: EXP-FWD-036 跨池带边校准
summary: 冻结全谱 Global–Local 后，用上一候选池的 64 个随机标签拟合仿射残差，下一池的裕量 MAE 降 17.9%，前 64 的粗命中持平。
page_type: evidence
status: draft
audience: 正向建模、主动学习与逆向设计研究者
owner: 正向模型负责人
last_reviewed: 2026-12-01
evidence_date: 2026-12-01
evidence_scope: 一个历史训练池到下一历史候选池的两带边回顾校准
dataset_scope: K5 全谱权重，DAT-198 随机 64 行拟合，DAT-199 完整 256 行评估，29 行有密核结论
evidence_level: solver_replay
evidence_status: pilot
validation_backend: mixed
reading_time: 4 minutes
primary_layer: L3
experiment_id: EXP-FWD-036
source_artifacts:
  - runs/20261201/EXP-FWD-036_202612012228/metrics.json
  - runs/20261201/EXP-FWD-036_202612012228/run.meta.json
  - runs/20261201/EXP-FWD-035_202612012223/external_dat199/freeze.json
---

# EXP-FWD-036 跨池带边校准

冻结 K5 全谱 Global–Local，在 EXP-DAT-198 已查询的 64 个随机晶胞上，把预测的两侧带边映射为两个频率残差。应用到下一批 256 个晶胞，仿射头把 B4–B5 / 0.57 裕量 MAE 从 **0.01087 降至 0.00892**。排名前 64 有 11 个粗网格命中，与原模型相同；其中已有密核确认的晶胞由 4 个变为 5 个。**当前可把校正后的带边用于候选复排试验。** 单看正裕量仍会漏掉 13 个粗正例中的 7 个，直接丢弃预测负例会损失可行设计。[完整指标与冻结名单](../../../runs/20261201/EXP-FWD-036_202612012228/metrics.json)

| 冻结全谱权重 | 带边校正 | 下边 / 上边 MAE | 裕量 MAE | 正裕量判定 TP / FP / FN | 前 64 粗命中 | 已确认 / 未做密核 |
|---|---|---:|---:|---:|---:|---:|
| Global–Local | 原值 | 0.01157 / 0.01222 | 0.01087 | 4 / 11 / 9 | 11 | 4 / 39 |
| Global–Local | 逐侧固定偏置 | 0.01126 / 0.01098 | 0.01085 | 8 / 20 / 5 | 11 | 5 / 40 |
| Global–Local | 仿射残差 | 0.00947 / 0.00986 | **0.00892** | 6 / 14 / 7 | 11 | 5 / 40 |
| ConvNeXt | 原值 | 0.01080 / 0.01094 | 0.00963 | 5 / 6 / 8 | **12** | 5 / 37 |
| ConvNeXt | 逐侧固定偏置 | 0.01096 / 0.01095 | 0.01023 | 5 / 10 / 8 | 12 | 5 / 36 |
| ConvNeXt | 仿射残差 | 0.01001 / 0.00987 | 0.00939 | 5 / 6 / 8 | 12 | 5 / 37 |

两套 seed 0 的正式 K5 权重均使用同一单成员纯裕量排序。每个骨干的三行共用同一批拟合样本、评估候选、物理标签和骨干权重，各方法按自己的裕量独立选出前 64。频率以 $a/\lambda$ 计，全部 256 行都有 9×9 波矢 TE MPB 频谱，13 个粗命中。已密核 29 个，确认 5 个。其他 227 个的密核状态未知，表中确认数为下限。历史训练集、开发结果及两池生成流程见[候选池迁移诊断](EXP-FWD-035-候选池迁移诊断.md)。同一骨干在 K5 验证和逆向候选上可能漏掉不同侧的带边。[K5 冻结权重回放](../../../runs/20261201/EXP-FWD-035_202612012223/frozen_reference/results.json)

**校正用了什么信息。** 逐侧固定偏置取随机 64 个晶胞的真实带边减预测带边的中位数。仿射头额外拟合四个斜率，两侧各有一个截距。每个候选只读取一次全谱预测，支持闭隙样本。整池 256 个预先算好的边缘应用仿射头，在本机 WSL 的 NumPy 热态计时约 13 微秒；这个计时仅覆盖 CPU 后处理。骨干打分、读写、GPU 传输、训练与 MPB 各自另计。[配置和判据](../../../experiments/research/EXP-FWD-036-冻结带边校准.md) · [输入、名单与权重校验](../../../runs/20261201/EXP-FWD-036_202612012228/run.meta.json)

两种骨干的仿射头均达到进入下一池复验的预设条件。Global–Local 的固定偏置也过门，但裕量 MAE 仅改善约 0.2%，阈值误报由 11 增至 20。接下来保留原值作为同模型对照，在新的独立母系上同时保存两种输出及名单，以同样 MPB 名额比较已确认命中与误报。真实部署还需计入取得校准标签的代价；本次复用了已有标签。[模型与选样采用条件](../../forward/planning/面向逆向设计的正向代理.md)

在仓库根目录运行 `python -m phc2d.workflows.forward.band_diagnostics.edge_calibration --config configs/research/exp_fwd_036_edge_calibration.yaml --output <重放目录>` 可从 [DAT-198](../../../runs/20261201/EXP-FWD-035_202612012223/frozen_reference/dat198/results.json) 和 [DAT-199](../../../runs/20261201/EXP-FWD-035_202612012223/external_dat199/freeze.json) 的逐行档案重新得到三组名单与指标。

若设计流程已有同一权重（`c8a30e043891…`）反归一化后的十带频谱，可直接在以上 81 个波矢上读取两侧带边。下面的 `spectrum` 是形状为 [晶胞, 波矢, 能带] 的 NumPy 数组，得到的 `margin` 可与原裕量并列作筛选参考。

```python
import json
from pathlib import Path
import numpy as np
from phc2d.forward.evaluation.edge_calibration import EdgeCorrection

metrics = json.loads(Path("runs/20261201/EXP-FWD-036_202612012228/metrics.json").read_text())
coeff = metrics["strong_gl_seed0"]["affine_residual"]["coefficients"]
head = EdgeCorrection(**{key: np.asarray(value) for key, value in coeff.items()})
edges = np.column_stack((spectrum[:, :, 3].max(axis=1), spectrum[:, :, 4].min(axis=1)))
lower, upper = head.predict(edges).T
margin = np.minimum(0.57 - lower, upper - 0.57)
```
