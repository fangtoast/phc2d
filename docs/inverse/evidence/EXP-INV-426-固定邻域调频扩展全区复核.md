---
title: EXP-INV-426 固定邻域调频扩展全区复核
summary: 固定邻域调频在十七对有效终点上保守覆盖持平，七号未决
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-426
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 固定邻域调频扩展全区复核
dataset_scope: 424 的 18 对开发终点，TE B3–B4 目标 0.49，四个新增结构全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-426_202612201108
---

# 固定邻域调频扩展全区复核

原四点路径与固定邻域路径有 14 对同形。补算其余 4 个新终点后，17 对共同通过数值门槛。两法在这 17 对中均有 14 个保守覆盖，没有新增或丢失。固定邻域相对原方案的平均裕量差为 +0.000299，95% 配对区间 [−0.000065, 0.000918]。有效数量与区间均未通过预设要求。

调频 7 号原方案保守覆盖。固定邻域终点的第三带峰在加密中从 0.491198 变到 0.491849，采样误差 0.000651 超过 0.0005，分辨率误差仅 0.000076。即使最终采样裕量为负，仍须保留未判定。[430](EXP-INV-430-七号末步增料量与选址.md) 的有限元诊断不能替代这一判定。

[逐例](../../../runs/20261220/EXP-INV-426_202612201108/design.csv) · [七号加密频率](../../../runs/20261220/EXP-INV-426_202612201108/case_7_1/refinement.json) · [核验](../../../runs/20261220/EXP-INV-426_202612201108/design.sha256)

[方案](../../../experiments/research/EXP-INV-426-固定邻域调频扩展全区复核.md) · [统计](../../../runs/20261220/EXP-INV-426_202612201108/metrics.json)
