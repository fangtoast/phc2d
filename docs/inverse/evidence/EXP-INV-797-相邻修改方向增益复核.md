---
title: EXP-INV-797 相邻修改方向增益复核
summary: 含方向和局部界面的模型优于原场能和两种统一比例，调频多达标一个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-797
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 相邻修改方向增益复核
dataset_scope: 783 同批 336 个起点，追加对照在改后结果回传前锁定。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-797_202612211154
---

# 相邻修改方向增益复核

九项比较均通过。与旧组拟合的统一比例相比，平均相对带宽提高 0.00661 个百分点，218 个共同开隙起点的中心绝对误差平均减少 0.00003224，未覆盖计零的相对带宽提高 0.00420 个百分点。

开隙和覆盖数量均为 218 和 137，调频从 31 增至 32。此处同时改变局部界面和方向建模。单独判断方向贡献应看 783 与总量的比较。下一步检验更丰富的候选。

[逐例](../../../runs/20261221/EXP-INV-797_202612211154/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-797_202612211154/verified.sha256)

[方案](../../../experiments/research/EXP-INV-797-相邻修改方向增益复核.md) · [统计](../../../runs/20261221/EXP-INV-797_202612211154/metrics.json)
