---
title: EXP-INV-503 中途峰位置与形状收益
summary: 四点外组新增三个正宽，组间增宽差仍不确定
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-503
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 中途峰位置与形状收益
dataset_scope: 67 个中途起点，已知正宽得失的事后分组
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-503_202612201647
---

# 中途峰位置与形状收益

中途第三带峰在四点外的 37 组中，使用形状校正比直接更新平均增宽 0.000237，正宽从 21 增至 24。四点内 30 组平均增宽 0.000056，正宽从 29 降至 28。两组收益差的 97.5% 区间 [−0.000036, 0.000409] 包含零。

仅在四点外使用形状校正，正宽为 53，直接更新为 50，全用形状为 52。条件规则比直接更新平均增宽 0.000131，比全用形状平均减少 0.000025。组间差异未通过，且分组受 6297 等案例启发。504 在新批验证，不修改 498 的主比较。

[逐例](../../../runs/20261220/EXP-INV-503_202612201647/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-503_202612201647/verified.sha256)

[方案](../../../experiments/research/EXP-INV-503-中途峰位置与形状收益.md) · [统计](../../../runs/20261220/EXP-INV-503_202612201647/metrics.json)
