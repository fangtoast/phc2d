---
title: EXP-INV-803 单点保护起点隔离
summary: 四例近重复导致四个整组移除，剩余 60 组 360 个起点。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-803
evidence_level: data_acceptance
evidence_date: 2026-12-21
evidence_scope: 单点保护起点隔离
dataset_scope: 802 全部 384 个起点，对照 59262 个去重参考。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-803_202612211240
---

# 单点保护起点隔离

周期平移、反射和旋转下允许最多 81 个像素差异。逐例有 380 个未匹配，按六元组保留 360 个，超过 48 组门槛。每个频率保留 180 个起点，不按物理表现筛选。804 复算原样。隔离仅针对列出的参考结构。

[逐例](../../../runs/20261221/EXP-INV-803_202612211240/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-803_202612211240/verified.sha256)

[方案](../../../experiments/research/EXP-INV-803-单点保护起点隔离.md) · [统计](../../../runs/20261221/EXP-INV-803_202612211240/metrics.json)
