---
title: EXP-INV-608 全边界单点响应组合选址
summary: 全边界单点响应产生两峰联合七步和 X 单峰二十八步方案，冻结路径等待全区复核。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-608
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 全边界单点响应组合选址
dataset_scope: 269260 原样的 366 个边界位置，基于 606 联合终点的三点频移
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-608_202612210047
---

# 全边界单点响应组合选址

逐一测量原母体全部边界的单点变化，组合时始终增去各 16 点。只考虑 X 和 M，二十八步后的局部差预测为 0.007202，但加入内部峰后预测为 −0.005090。同时考虑两峰的方案走七步，预测为 0.000515。单点叠加未计算不同修改的相互影响。

609 重算全部路径，610 复核等步数和终点。该实验已有内部峰位置，不能证明在未知结构上能自动发现该峰。

[路径](../../../runs/20261221/EXP-INV-608_202612210047/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-608_202612210047/verified.sha256)

[方案](../../../experiments/research/EXP-INV-608-全边界单点响应组合选址.md) · [统计](../../../runs/20261221/EXP-INV-608_202612210047/metrics.json)
