---
title: EXP-INV-837 同分保留与最大余量的覆盖差异
summary: 预测均未覆盖时改按余量选择，十项方向法恢复三个有限元命中，总量法恢复四个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-837
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 同分保留与最大余量的覆盖差异
dataset_scope: 同一批结构，原样优先与 807 最大余量选择回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-837_202612211704
---

# 同分保留与最大余量的覆盖差异

四项中两法均改选 148 次，覆盖仍为 123。七项和十项中方向法均改选 227 次，恢复 70、140、374，覆盖从 128 增到 131。总量法均改选 228 次，另恢复 334，从 127 增到 131。两法均未丢失原命中。

上述四例十项改选动作与 824 的七项 MPB 对照一致。70 和 334 的方案在 MPB 内缩后仍覆盖，140 和 374 的方案标称余量分别为 −0.000267、−0.000419。有限元恢复数不能直接用作跨求解器收益。

[逐例](../../../runs/20261221/EXP-INV-837_202612211704/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-837_202612211704/verified.sha256)

[方案](../../../experiments/research/EXP-INV-837-同分保留与最大余量的覆盖差异.md) · [统计](../../../runs/20261221/EXP-INV-837_202612211704/metrics.json)
