---
title: EXP-INV-630 无训练物理筛选独立验证
summary: MPB 下方向模型比两种无训练规则各多一例保守正宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-630
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 无训练物理筛选独立验证
dataset_scope: 已见 74 个起点，78 个新增不同掩膜，复用 623 和 616。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-630_202612210238
---

# 无训练物理筛选独立验证

四臂在 74 个起点上均有效。对数能量、逆介电常数相对变化、方向模型、全量复算的保守正宽数为 28、28、29、29。方向相对两种规则平均有符号宽度增加 25.33 和 384.65，配对 97.5% 区间为 [9.64,42.65]、[311.65,463.36]，单位为归一化频率百万分之一。达到本批 MPB 门槛。M9 新计算分配 43.39 核时。

两项新增均来自 203741。两种规则的宽度为 104 和 157，低于各自误差门槛 315 和 267，方向法宽度 306 高于门槛 202。288541 的逆介电常数规则由 625 的 FEM 名义正宽 49 变为 MPB 的 −145。625 的联合判据仍未通过，不能把这个差异解释为学习优势在不同求解器中均稳定。新起点保留 626 的冻结主比较。

[逐例](../../../runs/20261221/EXP-INV-630_202612210238/design.csv) · [分片](../../../runs/20261221/EXP-INV-630_202612210238/shard_ledger.csv) · [核验](../../../runs/20261221/EXP-INV-630_202612210238/design.sha256)

[方案](../../../experiments/research/EXP-INV-630-无训练物理筛选独立验证.md) · [统计](../../../runs/20261221/EXP-INV-630_202612210238/metrics.json)
