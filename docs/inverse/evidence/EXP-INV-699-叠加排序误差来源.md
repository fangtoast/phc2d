---
title: EXP-INV-699 叠加排序误差来源
summary: 两次错误均发生在原十四点，密集搜索未改变十六组的优劣。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-699
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 叠加排序误差来源
dataset_scope: 695 两种选址分歧的 16 组，192 FEM 回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-699_202612210648
---

# 叠加排序误差来源

按频率法终点减带宽法终点，预测带宽差相对同点实算的平均绝对误差从 391.08 降至 79.71，相对全区实算从 401.76 降至 72.55。单位为归一化频率百万分之一。14 点实算与全区实算均为 14 胜 2 负，未见胜负翻转。

483510 与 491965 都只差一对换位。频率法分别预期 +155.43 和 +37.69，实算 −55.88 和 −22.85。争议换位与其他换位最近距离分别约 6.71 和 1.41 个像素。仅凭相邻关系不能描述两个反例，下一步直接求解两两换位的交互频移。

[分解](../../../runs/20261221/EXP-INV-699_202612210648/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-699_202612210648/verified.sha256)

[方案](../../../experiments/research/EXP-INV-699-叠加排序误差来源.md) · [统计](../../../runs/20261221/EXP-INV-699_202612210648/metrics.json)
