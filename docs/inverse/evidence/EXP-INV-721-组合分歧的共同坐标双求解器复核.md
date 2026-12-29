---
title: EXP-INV-721 组合分歧的共同坐标双求解器复核
summary: 统一波矢坐标后 MPB 七项比较翻转，仍有跨求解器分歧。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-721
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 组合分歧的共同坐标双求解器复核
dataset_scope: 24 个不同掩膜配对，按 681 共同有效组归一。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-721_202612210736
---

# 组合分歧的共同坐标双求解器复核

末轮相对十二点和首轮各有 12 和 10 个有效分歧。合并带边位置后，MPB 128 各有 4 和 3 项变号，FEM 192 均无翻转。MPB 256 与 FEM 384 同向的有 10 和 8 项，其中通过两档方向稳定判据且同向的有 9 和 7 项。

计入相同选择后，末轮相对两对照平均带宽差在 MPB 256 为 +2.71、+0.93，在 FEM 384 为 +5.18、+3.63，单位为归一化频率百万分之一。共同有限点能解释部分差异，不能重判 681 的独立搜索结果。

[逐例](../../../runs/20261221/EXP-INV-721_202612210736/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-721_202612210736/verified.sha256)

[方案](../../../experiments/research/EXP-INV-721-组合分歧的共同坐标双求解器复核.md) · [统计](../../../runs/20261221/EXP-INV-721_202612210736/metrics.json)
