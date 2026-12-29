---
title: EXP-INV-833 临界方案高分辨率对照
summary: 提高分辨率后，160 和 207 两个方向推荐均失去目标，备用方案均保留覆盖。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-833
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 临界方案高分辨率对照
dataset_scope: 两例入选结构的四个方案，MPB 全区分辨率 192，带边复核 224、256。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-833_202612211519
---

# 临界方案高分辨率对照

160 号目标 0.44，方案 20 的上带边为 0.439902，方案 36 内缩后仍有 0.001595 余量。207 号目标 0.49，方案 43 的上带边为 0.489672，方案 29 内缩后仍有 0.001588 余量。四项均通过本轮数值判定。

这两例支持保留足够频率余量。207 的备用方案在 826 初始分辨率下仍记未决，不回填 832 的共同样本统计。

[逐例](../../../runs/20261221/EXP-INV-833_202612211519/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-833_202612211519/verified.sha256)

[方案](../../../experiments/research/EXP-INV-833-临界方案高分辨率对照.md) · [统计](../../../runs/20261221/EXP-INV-833_202612211519/metrics.json)
