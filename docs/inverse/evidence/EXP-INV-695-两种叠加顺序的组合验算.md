---
title: EXP-INV-695 两种叠加顺序的组合验算
summary: 同样十四点下先叠加频率的设计在 16 个分歧组中 14 胜 2 负。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-695
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 两种叠加顺序的组合验算
dataset_scope: 679 同批 120 个起点，192 FEM 与原有同掩膜结果。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-695_202612210635
---

# 两种叠加顺序的组合验算

按全体起点统计，逐点叠加频率再选带边相对直接相加带宽，平均有符号带宽提高 25.51，95% 配对区间 [9.13, 46.22]，单位为归一化频率百万分之一。104 组完全相同。频率法开隙 44 组，带宽法 43 组，无丢失，通过 694 的预设比较。

唯一新增的 500352 从 −0.000114 变为 +0.000061，接近零点。483510 与 491965 退步。该比较复用 679 的同一批起点，不能称为独立新样本。需复核组合频移和 MPB 判定。

[逐组](../../../runs/20261221/EXP-INV-695_202612210635/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-695_202612210635/verified.sha256)

[方案](../../../experiments/research/EXP-INV-695-两种叠加顺序的组合验算.md) · [统计](../../../runs/20261221/EXP-INV-695_202612210635/metrics.json)
