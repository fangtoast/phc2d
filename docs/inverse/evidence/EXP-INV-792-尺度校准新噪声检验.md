---
title: EXP-INV-792 尺度校准新噪声检验
summary: 尺度校准优于共享系数和按方案匹配，未超过方向点估计，覆盖概率误差改善未确认。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-792
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 尺度校准新噪声检验
dataset_scope: 783 同批 336 个起点及 2016 个修改。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-792_202612211126
---

# 尺度校准新噪声检验

四法均覆盖 137 个起点。尺度校准与方向点估计有 5 次选择不同，平均得分差 0.00000023，98.75% 区间跨零。相对共享系数和按方案匹配的差分别为 0.00002287 和 0.00000462，区间下界均为正。

覆盖概率均方误差从 0.002253 降至 0.002231，差值区间跨零。继续保留较简单的方向点估计，优先分析候选限制。

[逐例](../../../runs/20261221/EXP-INV-792_202612211126/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-792_202612211126/verified.sha256)

[方案](../../../experiments/research/EXP-INV-792-尺度校准新噪声检验.md) · [统计](../../../runs/20261221/EXP-INV-792_202612211126/metrics.json)
