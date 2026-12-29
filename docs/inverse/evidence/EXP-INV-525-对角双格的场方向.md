---
title: EXP-INV-525 对角双格的场方向
summary: 场方向改善四背景综合预测，却使原状子组误差上升，未通过预设判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-525
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角双格的场方向
dataset_scope: 523 的 68 对去料格和四种背景，494 拟合、511 检验，固定第四带波矢
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-525_202612201836
---

# 对角双格的场方向

加入两格场梯度沿连线与垂线的相关性差后，两档网格均有 31/33 个验证起点的四背景平均误差下降。单位为归一化频率的百万分之一。

| 网格 | 四背景基准 | 加方向 | 误差差的 97.5% 区间 | 原状基准 | 原状加方向 |
|---|---:|---:|---:|---:|---:|
| 192 | 34.89 | 20.10 | [−20.15, −9.92] | 14.59 | 20.07 |
| 256 | 34.11 | 19.52 | [−19.72, −9.87] | 14.64 | 19.75 |

拟合组的 52034 在 256 网格原状下，基准预测 −38.5，加入方向后 +17.1，实算 +4.7。方向修正了该例的符号，但不能代表未参与拟合的起点。原状误差退步，因此不把该项直接用于正式设计。526 单独检验在其他晶胞上选择去料位置的价值。

首次核验把格对序号读作批次，在拟合前由组数断言拦截。按原 494、511 分组校正列索引并重验，求解输入及模型口径未变。

[逐对](../../../runs/20261220/EXP-INV-525_202612201836/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-525_202612201836/verified.sha256)

[方案](../../../experiments/research/EXP-INV-525-对角双格的场方向.md) · [统计](../../../runs/20261220/EXP-INV-525_202612201836/metrics.json)
