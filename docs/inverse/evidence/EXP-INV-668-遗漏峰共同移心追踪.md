---
title: EXP-INV-668 遗漏峰共同移心追踪
summary: 441348 重新定位后 12 点子集相对原样仍为正，同时补峰谷改善更大，均未开隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-668
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 遗漏峰共同移心追踪
dataset_scope: 三个新峰开发起点，五臂共同移心，256 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-668_202612210523
---

# 遗漏峰共同移心追踪

14 个初始位置与 667 的同网格 FEM 频率差为零。末两轮各组最大带边移动依次 1.72、0.01、8.92 个归一化频率百万分之一，均低于 10 的阈值。

| 起点 | 全换位 | 12 点子集 | 单补峰 | 补峰谷 |
|---|---:|---:|---:|---:|
| 352331 | +618 | +445 | +655 | +655 |
| 391488 | +742 | +742 | +742 | +742 |
| 441348 | −892 | +48 | 0 | +166 |

表中为相对原样的有符号带宽差，单位同上。441348 的原样第三带峰在 (−0.36181, 0.01494) 附近，全换位峰在 (−0.28717, 0.02249) 附近。单补峰保留原样，反而放弃 12 点子集的小幅改善。五臂第四带谷均在 M。该组仍闭隙，需跨求解器验证移心后的方向。

[逐组位置及带宽](../../../runs/20261221/EXP-INV-668_202612210523/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-668_202612210523/verified.sha256)

[方案](../../../experiments/research/EXP-INV-668-遗漏峰共同移心追踪.md) · [统计](../../../runs/20261221/EXP-INV-668_202612210523/metrics.json)
