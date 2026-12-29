---
title: EXP-INV-778 跨求解器偏差修正与调频选择
summary: 原样偏差修正提高既有终点的平均调频精度，未超过均值修正，三法均达标 75 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-778
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨求解器偏差修正与调频选择
dataset_scope: B3–B4 TE，已见 384 个起点六种终点的重排，372 个共同有效。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-778_202612211034
---

# 跨求解器偏差修正与调频选择

原样偏差修正相对未修正改变 23 次选择，在 270 个共同开隙起点上中心误差平均降低 21.18 个归一化频率百万分之一，97.5% 区间 [10.38,33.71]。相对其他组平均修正仅改变 4 次，降幅 0.84，区间 [0,1.94]。三法均开隙 270 个。

这里需要每个候选的有限元计算和原样 MPB 信息。现有结果不足以支持额外原样求解的成本。后续评价保留共享偏差基线。

[逐例](../../../runs/20261221/EXP-INV-778_202612211034/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-778_202612211034/verified.sha256)

[方案](../../../experiments/research/EXP-INV-778-跨求解器偏差修正与调频选择.md) · [统计](../../../runs/20261221/EXP-INV-778_202612211034/metrics.json)
