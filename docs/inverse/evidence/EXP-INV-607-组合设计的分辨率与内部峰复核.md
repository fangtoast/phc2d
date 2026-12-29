---
title: EXP-INV-607 组合设计的分辨率与内部峰复核
summary: 269260 的联合终点在四档 FEM 局部复核中均为正宽，384 网格宽度为 0.000163。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-607
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 组合设计的分辨率与内部峰复核
dataset_scope: 一个选例，四种设计，192 至 384 对齐网格，局部竞争峰与 X、M
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-607_202612210039
---

# 组合设计的分辨率与内部峰复核

四档分辨率上，联合方案始终优于原样、最佳单步和 X 路终点。384 网格上四者的有符号宽度如下，单位为归一化频率百万分之一。

| 方案 | 384 宽度 | 相对 320 的绝对变化 |
|---|---:|---:|
| 组合 17 | −86.0 | 2.60 |
| 单步 41 | 87.8 | 2.53 |
| X 路八步 | −413.8 | 2.38 |
| 联合四步 | 163.1 | 2.46 |

各档最高点均在局部网格内部。联合相对最佳单步的优势约 75.2，超过双方漂移之和的两倍，通过预设局部稳定性检查。高分辨率仅复核局部与指定对称点，605 的 MPB 全区及误差判据独立保留。仍需在未按结果选取的起点上验证。

[逐档复核](../../../runs/20261221/EXP-INV-607_202612210039/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-607_202612210039/verified.sha256)

[方案](../../../experiments/research/EXP-INV-607-组合设计的分辨率与内部峰复核.md) · [统计](../../../runs/20261221/EXP-INV-607_202612210039/metrics.json)
