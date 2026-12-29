---
title: EXP-INV-431 七号提前保留上带边余量
summary: 七号提前保护上带边改善两档网格裕量，但没有恢复覆盖
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-431
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 七号提前保留上带边余量
dataset_scope: 固定路径七号，第六步后分支，183 点双网格 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-431_202612201125
---

# 七号提前保留上带边余量

要求第七步预测上带边不低于校正目标，实际上侧余量从 −0.000579 变到 +0.000977。第八步后，183 点裕量在 128 网格从 −0.001807 改善到 −0.001355，在 192 网格从 −0.001942 改善到 −0.001560。通过本例改善判据，未修复。探索档 0.001、0.002 在 128 网格分别达到 −0.001302、−0.000955，仍未覆盖。

第七、第八步增料从 64、14 变为 49、32，两步总量从 78 到 81，终点相差 25 个像素。最强保护档为 26、57，总量 83，终点相差 49 个像素。第八步四条路径均双侧越界。保护上带边改变了增料时机和位置，无法单独解释为总量效应。下一步应检验是否能在上带边受限前用等面积交换拉开两带。

[逐步增料与双侧余量](../../../runs/20261220/EXP-INV-431_202612201125/overlap.csv) · [核验](../../../runs/20261220/EXP-INV-431_202612201125/verified.sha256)

[方案](../../../experiments/research/EXP-INV-431-七号提前保留上带边余量.md) · [统计](../../../runs/20261220/EXP-INV-431_202612201125/metrics.json)
