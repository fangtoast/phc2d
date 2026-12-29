---
title: EXP-INV-700 带宽相加方案独立验算
summary: 十个补充终点均通过数值检查，四个保守开隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-700
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 带宽相加方案独立验算
dataset_scope: 694 的带宽相加方案中 681 未覆盖的十个终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-700_202612210650
---

# 带宽相加方案独立验算

十个终点的 MPB 采样和分辨率误差均不超过各自 0.0005 的限制，其中四个带宽超过两项误差之和的两倍。M9 用时 1991 秒，分配 5.53 核时。该批按方案差异及已有掩膜筛选，不能据此估计完整开隙率。由 701 合并 681 的共同有效起点后再判两种叠加顺序。

[逐项](../../../runs/20261221/EXP-INV-700_202612210650/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-700_202612210650/verified.sha256)

[方案](../../../experiments/research/EXP-INV-700-带宽相加方案独立验算.md) · [统计](../../../runs/20261221/EXP-INV-700_202612210650/metrics.json)
