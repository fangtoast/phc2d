---
title: EXP-INV-623 有限复算三模型独立验证
summary: 方向法在已见起点通过两项 MPB 对照，相对几何法多一个保守正宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-623
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 有限复算三模型独立验证
dataset_scope: 621 的 74 个已见起点，复用 616 并新增 78 个不同掩膜。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-623_202612210220
---

# 有限复算三模型独立验证

74 组四臂均有效。比例、局部几何、方向和全量复算的保守正宽数为 29、28、29、29。方向法相对比例、几何的平均有符号宽度增量分别为 27.67、15.57，配对 97.5% 区间为 [13.13,44.16]、[1.21,31.52]，单位为归一化频率百万分之一。两项满足预设门槛。方向法相对全量差 0.66，区间 [−11.78,14.21]，没有做等效检验。

相对几何法唯一新增的保守正宽为 203741。几何法的宽度 104 低于误差门槛 315，方向法的 306 高于门槛 202。两者名义宽度均正。622 的 FEM 几何对照区间仍跨零，不能据此宣称跨求解器稳定优势。M9 本批分配 40.25 核时。保留 630 无训练基线和 626 新起点的独立检验。

[逐例](../../../runs/20261221/EXP-INV-623_202612210220/design.csv) · [分片](../../../runs/20261221/EXP-INV-623_202612210220/shard_ledger.csv) · [核验](../../../runs/20261221/EXP-INV-623_202612210220/design.sha256)

[方案](../../../experiments/research/EXP-INV-623-有限复算三模型独立验证.md) · [统计](../../../runs/20261221/EXP-INV-623_202612210220/metrics.json)
