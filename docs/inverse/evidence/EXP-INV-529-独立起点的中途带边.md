---
title: EXP-INV-529 独立起点的中途带边
summary: 75 个新起点均有同场匹配，两邻增料的第三带固定点平均频降比一邻大约四分之一。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-529
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 独立起点的中途带边
dataset_scope: 75 个独立周期随机场中途晶胞，B3–B4 TE，192 与 256 网格 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-529_202612201849
---

# 独立起点的中途带边

在 75 个晶胞各走五步等面积更新后，冻结第三带峰位置。每个晶胞匹配两个原场能量相差不超过 5% 的空气格，分别与一格、两格介质共边。在各位置分别增加一格介质。下表为归一化频率的百万分之一。

| 网格 | 一邻平均频降 | 两邻平均频降 | 两邻更强 | 扣除同网格场能量一阶预测后的差值和 97.5% 区间 |
|---|---:|---:|---:|---:|
| 192 | 212.4 | 268.0 | 58/75 | 57.9 [43.3, 72.2] |
| 256 | 213.4 | 267.7 | 58/75 | 58.3 [43.8, 72.6] |

原始差值和扣除粗网格场能量预测的差值也均通过预设判据。两邻与一邻的平均频降之比为 1.262 和 1.254。这里只验证原峰处的单格频率响应，尚不能推断新峰仍在原位置。全部 75 个起点保留用于 530、531。

[逐例](../../../runs/20261220/EXP-INV-529_202612201849/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-529_202612201849/verified.sha256)

[方案](../../../experiments/research/EXP-INV-529-独立起点的中途带边.md) · [统计](../../../runs/20261220/EXP-INV-529_202612201849/metrics.json)
