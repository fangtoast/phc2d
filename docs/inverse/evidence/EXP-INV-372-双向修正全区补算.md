---
title: EXP-INV-372 双向修正全区补算
summary: 双向修正在原场方向分歧中七胜两负，四个区间均跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-372
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双向修正全区补算
dataset_scope: 合并 368 和新增 19 个结构，32 个起点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-372_202612200722
---

# 双向修正全区补算

29 个起点的终点可配对。双向相对正向、反向、原场方向、直接相加的有符号带宽均差依次为 +0.000042、+0.000020、+0.000098、+0.000120。四个 98.75% 区间均跨零。相对原场方向的九次分歧中七胜两负，仍未通过预定判据。

双向 64 次中 44 次确认开隙，两次未决。与原样可比的 56 次中 34 次展宽。正向、反向的开隙数和改善数相同。固定减料方向的展宽效果不能直接推断指定频率覆盖，见 [386 方向诊断](EXP-INV-386-带边残差与逐点复核.md)。[逐项](../../../runs/20261220/EXP-INV-372_202612200722/design.csv) · [核验](../../../runs/20261220/EXP-INV-372_202612200722/design.sha256)

[方案](../../../experiments/research/EXP-INV-372-双向修正全区补算.md) · [统计](../../../runs/20261220/EXP-INV-372_202612200722/metrics.json)
