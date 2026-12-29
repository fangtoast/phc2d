---
title: EXP-INV-826 临界回退的独立带边复核
summary: 160 号备用方案内缩后仍覆盖 0.44，207 号备用方案的分辨率差超限。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-826
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 临界回退的独立带边复核
dataset_scope: 两例锁定备用方案，MPB 全区有限网格与带边局部细化。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-826_202612211438
---

# 临界回退的独立带边复核

160 号方案 36 的带边为 0.438280、0.442694，扣除两项误差后目标余量为 0.001533。207 号方案 29 的标称余量为 0.001868，但下带边从分辨率 128 到 160 变化 0.000543，超过 0.0005，保留未决。两例都由 814 的固定保护预先选定。

832 将其与方向推荐和原样作同口径比较，833 在更高分辨率独立复算。

[逐例](../../../runs/20261221/EXP-INV-826_202612211438/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-826_202612211438/verified.sha256)

[方案](../../../experiments/research/EXP-INV-826-临界回退的独立带边复核.md) · [统计](../../../runs/20261221/EXP-INV-826_202612211438/metrics.json)
