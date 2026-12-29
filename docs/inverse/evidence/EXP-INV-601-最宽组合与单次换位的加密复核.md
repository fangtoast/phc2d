---
title: EXP-INV-601 最宽组合与单次换位的加密复核
summary: 两个组合最宽者及各自最弱单步邻居均未通过 MPB 保守开闭翻转判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-601
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 最宽组合与单次换位的加密复核
dataset_scope: 600 选定的两个起点、四个混合终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-601_202612210018
---

# 最宽组合与单次换位的加密复核

269260 的组合 39 与 119 在 MPB 的有符号宽度为 −0.000106 和 −0.000332，同为名义负宽，方向与 602 一致，均在误差范围内。293503 的 6 和 0 为 +0.000180 和 +0.000072，前者未过数值门，后者未排除零。两组都不能确认开闭翻转。

593 的两个原样均保守闭隙。598 的学习终点与本轮混合终点都未能确认新开隙。269260 后续转向 602 补峰修正后的 17 号组合，605 独立验证。

[逐例](../../../runs/20261221/EXP-INV-601_202612210018/design.csv) · [核验](../../../runs/20261221/EXP-INV-601_202612210018/design.sha256)

[方案](../../../experiments/research/EXP-INV-601-最宽组合与单次换位的加密复核.md) · [统计](../../../runs/20261221/EXP-INV-601_202612210018/metrics.json)
