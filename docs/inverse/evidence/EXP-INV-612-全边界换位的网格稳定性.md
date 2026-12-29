---
title: EXP-INV-612 全边界换位的网格稳定性
summary: 全边界联合七步通过四档局部 FEM 判据，384 网格正宽 0.000477。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-612
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 全边界换位的网格稳定性
dataset_scope: 269260 起点的四个 609 终点与 607 联合参考，局部网格复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-612_202612210056
---

# 全边界换位的网格稳定性

192、256、320、384 各档联合七步的局部宽度依次为 489、483、479、477，单位为归一化频率百万分之一。384 网格下，原参考为 163、联合第一步 291、X 第七步 −873、X 第二十八步 −4144。相同七步宽度差约为 1350。

最高两档四个终点的宽度绝对变化均不足 3，最高点均未触及内部检查网格的边界，满足预设漂移判据。只对已知限制区域和两个对称点成立。610 的全区与 611 的共同位置 MPB 结果另列。

[逐档](../../../runs/20261221/EXP-INV-612_202612210056/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-612_202612210056/verified.sha256)

[方案](../../../experiments/research/EXP-INV-612-全边界换位的网格稳定性.md) · [统计](../../../runs/20261221/EXP-INV-612_202612210056/metrics.json)
