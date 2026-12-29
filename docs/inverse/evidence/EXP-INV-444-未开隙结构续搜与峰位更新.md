---
title: EXP-INV-444 未开隙结构续搜与峰位更新
summary: 19 组失败结构续搜时，更新峰位后有 8 组正宽，沿用旧点有 7 组。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-444
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 未开隙结构续搜与峰位更新
dataset_scope: 438 中四法均未开隙的 19 组，283 点 FEM 开发复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-444_202612201309
---

# 未开隙结构续搜与峰位更新

对首次交换 40 像素后仍未开隙的 19 个结构，继续交换 40 像素。沿用原测点有 7 个正宽，更新峰位后有 8 个。唯一改变开隙判定的是 36 号，有符号宽度从共同起点的 −0.003981 变为旧点法的 −0.000798、更新法的 0.001312。

更新法相对共同起点平均增宽 0.004510，97.5% 区间 [0.003872, 0.005108]。相对旧点法平均增宽 0.000458，区间 [0.000051, 0.000923]。其中 8 组测点未变。结果通过有限点判据，主要收益来自继续修改。更新位置的额外收益由 [450](../../../experiments/research/EXP-INV-450-峰位更新续搜全区复核.md) 全区复核。

[逐例宽度](../../../runs/20261220/EXP-INV-444_202612201309/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-444_202612201309/verified.sha256)

[方案](../../../experiments/research/EXP-INV-444-未开隙结构续搜与峰位更新.md) · [统计](../../../runs/20261220/EXP-INV-444_202612201309/metrics.json)
