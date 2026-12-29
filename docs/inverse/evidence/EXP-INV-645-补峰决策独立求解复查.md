---
title: EXP-INV-645 补峰决策独立求解复查
summary: 双网格额外拦截两例，其中一例超过保守误差。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-645
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 补峰决策独立求解复查
dataset_scope: 635 二值 MPB 的 85 个有效起点终点对，另两例未决。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-645_202612210349
---

# 补峰决策独立求解复查

按已冻结的 FEM 决定回放二值 MPB。高对称点及七点并集均拦截 2 例，均超过保守误差。加入粗网格直接、校正或两者共同补点，均拦截 4 例、其中 3 例超过保守误差。共同有效组未误弃改善。七点与双网格相对无条件接受的平均带宽增量分别为 29.25 和 49.42 个归一化频率百万分之一，保守正宽均从 31 增至 32。

新增拒绝中的 441348 退步超过保守误差，350347 未超过。644 中误弃的 336855 起点未通过 MPB 数值判据，不能据此排除误弃风险。现有证据支持在新样本中继续评价简单补点。

[拒绝记录](../../../runs/20261221/EXP-INV-645_202612210349/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-645_202612210349/verified.sha256)

[方案](../../../experiments/research/EXP-INV-645-补峰决策独立求解复查.md) · [统计](../../../runs/20261221/EXP-INV-645_202612210349/metrics.json)
