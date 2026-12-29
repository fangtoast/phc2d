---
title: EXP-INV-548 远端带边迁移的截面追踪
summary: 59410 两分支加入远端截面后均由三点正宽转为负宽。交互分支满足截面峰位平滑判据，形状分支首步超限。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-548
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 远端带边迁移的截面追踪
dataset_scope: 59410 两分支，9 档逆介电常数插值，各 87 个波矢，双网格 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-548_202612202030
---

# 远端带边迁移的截面追踪

同一 FEM 求解器内扩大波矢覆盖即可复现 540 的负宽。256 网格下，形状分支终点从三点的 +0.002529 降到 −0.005873，交互分支从 +0.003328 降到 −0.005220。192 网格的截面补点结果分别为 −0.005912 和 −0.005257。

按共同远端参考到新峰的距离归一，两档网格得到相同的峰站序列。

| 分支 | 起点 | 1/8 | 2/8 | 3/8 | 4/8 | 5/8 | 6/8 | 7/8 | 终点 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 形状 | 0.125 | 0.5 | 0.625 | 0.625 | 0.75 | 0.75 | 0.875 | 0.875 | 1 |
| 交互 | 0.25 | 0.5 | 0.625 | 0.75 | 0.75 | 0.75 | 0.875 | 0.875 | 1 |

形状分支首步移动 0.375，超过 0.25，未通过原判据。交互分支通过。峰位变化说明固定远端点会漏掉新的限制位置。549 在首段加入更细的路径采样，检查这一跳变。截面不能证明全区峰唯一。

[逐例](../../../runs/20261220/EXP-INV-548_202612202030/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-548_202612202030/verified.sha256)

[方案](../../../experiments/research/EXP-INV-548-远端带边迁移的截面追踪.md) · [统计](../../../runs/20261220/EXP-INV-548_202612202030/metrics.json)
