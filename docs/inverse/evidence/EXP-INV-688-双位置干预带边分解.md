---
title: EXP-INV-688 双位置干预带边分解
summary: 单增介质触发峰位转移，两个撤销位置在组合后的带宽排序与单独撤销时相反。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-688
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 双位置干预带边分解
dataset_scope: 574974 六种干预，192 FEM 每臂 1602 点，特选案例。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-688_202612210617
---

# 双位置干预带边分解

单独在 (51,52) 增加介质已使最高峰离开原峰，移到约 (−0.1875, −0.0265)。单独撤销另两个位置之一均未触发转移。下表为相对原样带宽变化，单位为归一化频率的百万分之一。单增和单撤改变面积，只作分解。

| 撤销位置 | 单撤 | 单增 | 组合实算 | 组合减去两项之和 |
|---|---:|---:|---:|---:|
| (5,28) | +43.64 | +355.76 | +168.79 | −230.62 |
| (44,9) | −139.56 | +355.76 | +275.11 | +58.91 |

两条路径固定在第三带原峰时，频移交互项分别为 +0.58、−0.04。改取最高点后，额外超出量的交互项分别为 +229.88、−58.82，足以翻转排序。该例提示应先合并各位置的频移，再比较竞争峰。另需 MPB 复核。

[逐项](../../../runs/20261221/EXP-INV-688_202612210617/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-688_202612210617/verified.sha256)

[方案](../../../experiments/research/EXP-INV-688-双位置干预带边分解.md) · [统计](../../../runs/20261221/EXP-INV-688_202612210617/metrics.json)
