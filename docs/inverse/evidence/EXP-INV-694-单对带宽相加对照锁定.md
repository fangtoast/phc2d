---
title: EXP-INV-694 单对带宽相加对照锁定
summary: 两种叠加顺序在 120 组中有 16 组选址不同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-694
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 单对带宽相加对照锁定
dataset_scope: 679 的 120 个起点，相同换位子集与十四点输入。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-694_202612210634
---

# 单对带宽相加对照锁定

频率叠加复现全部 120 个既有选择。带宽相加与其在 16 组产生不同组合，其中 6 组可复用既有其他臂，10 组需要追加计算。仅凭分歧数无法判断设计优劣。后续按全体 120 组配对评价。

[逐项](../../../runs/20261221/EXP-INV-694_202612210634/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-694_202612210634/verified.sha256)

[方案](../../../experiments/research/EXP-INV-694-单对带宽相加对照锁定.md) · [统计](../../../runs/20261221/EXP-INV-694_202612210634/metrics.json)
