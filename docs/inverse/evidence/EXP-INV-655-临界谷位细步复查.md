---
title: EXP-INV-655 临界谷位细步复查
summary: 336855 四组增量保持正值，最优位置触及外圈。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-655
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 临界谷位细步复查
dataset_scope: 336855 两结构，256、320 网格 MPB 和 FEM，三个固定半径。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-655_202612210446
---

# 临界谷位细步复查

加入三档邻域后，MPB 256、320 的增量分别为 +302.37、+288.72，FEM 为 +226.04、+233.32，单位为归一化频率百万分之一。最后两档各带边最大移动不足 0.006，局部判据通过。

四组计算均有极值落在首档最大半径位置。继续缩小原窗口可能看不到进一步移动。657 将以这些位置为新中心向外检查。该结果不替代 654 的预设比较。

[逐档](../../../runs/20261221/EXP-INV-655_202612210446/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-655_202612210446/verified.sha256)

[方案](../../../experiments/research/EXP-INV-655-临界谷位细步复查.md) · [统计](../../../runs/20261221/EXP-INV-655_202612210446/metrics.json)
