---
title: EXP-INV-489 等面积整步频移学习
summary: 用整步交换拟合形状系数使迁移批十三点带宽误差下降约四成
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-489
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等面积整步频移学习
dataset_scope: 78 个训练起点、67 个迁移起点，每例四个连续交换步
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-489_202612201627
---

# 等面积整步频移学习

对 67 个起点固定原有选址，整步带宽预测的平均绝对误差由一阶物理的 239.43 降至 139.19，单位为归一化频率的百万分之一。只分增减为 234.86，再分正交邻接为 221.38。形状减三种对照的双侧 98.33% 区间依次为 [−154.92, −50.62]、[−128.40, −66.24]、[−111.52, −55.49]。

形状信息在相同动作的预测中有增益。该系数来自八格同步交换，不能直接解释单格填充。490 用于实际选址，491 独立拆看单格响应。

[逐例](../../../runs/20261220/EXP-INV-489_202612201627/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-489_202612201627/verified.sha256)

[方案](../../../experiments/research/EXP-INV-489-等面积整步频移学习.md) · [统计](../../../runs/20261220/EXP-INV-489_202612201627/metrics.json)
