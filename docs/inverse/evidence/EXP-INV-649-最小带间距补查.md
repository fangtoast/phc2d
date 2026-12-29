---
title: EXP-INV-649 最小带间距补查
summary: 四种补点均未改变拒绝决定。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-649
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 最小带间距补查
dataset_scope: 644 同组 87 例，按两结构粗网格各预选一个非高对称位置。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-649_202612210411
---

# 最小带间距补查

以 644 直接方案为对照，最小带间距、最高第三带、最低第四带、远离高对称点分别增加 102、65、99、87 个终点测点，均保留原来的四例拦截、一次误弃、35 个正宽，平均宽度不变。最小带间距没有额外收益。

336855 起点带宽高估约 0.001246，超过实际改善 0.000208。只补终点不能恢复该例。对 332145 和 402834，新增测点也没有发现足以改变决定的更高第三带峰。650 从离开高对称点的第三带高点出发，在两结构上共同追踪峰谷。

[逐例](../../../runs/20261221/EXP-INV-649_202612210411/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-649_202612210411/verified.sha256)

[方案](../../../experiments/research/EXP-INV-649-最小带间距补查.md) · [统计](../../../runs/20261221/EXP-INV-649_202612210411/metrics.json)
