---
title: EXP-INV-759 双带方向场预测相邻损失
summary: 两带分开拟合后移除方向的频宽误差进一步下降，新增方向未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-759
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 双带方向场预测相邻损失
dataset_scope: 757 固定反向干预，第三带复用 106 例并补算 14 例。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-759_202612210928
---

# 双带方向场预测相邻损失

按起点留出，分别用原第三带峰、第四带谷的方向场预测配对差，再相减。移除组频宽差平均绝对误差从 34.07 降至 21.62，45/69 改善，降幅 97.5% 区间 [6.01,19.78]。新增组从 56.13 降至 37.50，41/67 改善，区间 [−3.49,55.06]。单位为归一化频率的百万分之一。

两带方向直接联合回归在移除和新增组分别为 22.84、67.92。下一步检验选择实际双换位的收益。

[逐例](../../../runs/20261221/EXP-INV-759_202612210928/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-759_202612210928/verified.sha256)

[方案](../../../experiments/research/EXP-INV-759-双带方向场预测相邻损失.md) · [统计](../../../runs/20261221/EXP-INV-759_202612210928/metrics.json)
