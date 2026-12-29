---
title: EXP-INV-779 方向交互三任务全区复算
summary: 全区复算保留逐点方向相对线性叠加的三项收益，未优于仅在原峰谷加入方向修正。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-779
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 方向交互三任务全区复算
dataset_scope: 384 个已见起点、2304 个改后结构，使用单点及三点实算。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-779_202612211041
---

# 方向交互三任务全区复算

365 点复算中，逐点方向相对线性叠加提高平均相对带宽 0.00692 个百分点、指定频率覆盖带宽 0.00472 个百分点，265 个共同开隙起点的平均中心误差减少 0.00003189。三项通过，四法开隙、调频达标、覆盖均为 265、27、165 个。与只在原峰谷加方向修正相比，分别只改选 1、1、0 次，三项未通过。

M9 分配 428.46 核时。首次下载失败后复用远端原包，摘要及全部分片核验通过。781 单独评价仅用原样场的选择。

[逐例](../../../runs/20261221/EXP-INV-779_202612211041/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-779_202612211041/verified.sha256)

[方案](../../../experiments/research/EXP-INV-779-方向交互三任务全区复算.md) · [统计](../../../runs/20261221/EXP-INV-779_202612211041/metrics.json)
