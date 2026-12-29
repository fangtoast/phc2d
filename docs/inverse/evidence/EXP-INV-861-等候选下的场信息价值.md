---
title: EXP-INV-861 等候选下的场信息价值
summary: 方向信息改善新组的三项设计评分，岭回归增强未稳定超过原方向模型。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-861
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 等候选下的场信息价值
dataset_scope: 855 的 360 个开发起点与 854 的 366 个新起点，原样加八个高场修改
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-861_202612212311
---

# 等候选下的场信息价值

在相同候选上，几何与原带边基线、加入方向信息的岭回归、原方向模型，依次开隙 228、231、231 个，调准 43、47、47 个，覆盖 138、140、141 个。候选中最多可分别达到 231、47、141 个。增强模型相对基线的三项评分均通过，相对原方向法均未通过。

中心预测平均绝对误差从原方向的 0.000128 降至增强版的 0.000093，仍少覆盖一个。调频候选本身限制了成功数，后续检验逐点选址能否产生更好的候选。此处均为同组有限元回放。

[逐例](../../../runs/20261221/EXP-INV-861_202612212311/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-861_202612212311/verified.sha256)

[方案](../../../experiments/research/EXP-INV-861-等候选下的场信息价值.md) · [统计](../../../runs/20261221/EXP-INV-861_202612212311/metrics.json)
