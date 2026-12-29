---
title: EXP-INV-632 新母系预选位置冻结
summary: 三个方法各预选 32 个位置，方向法与另两法平均共有约 27 和 28 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-632
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新母系预选位置冻结
dataset_scope: 87 个新起点，固定 626 的五折平均系数。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-632_202612210243
---

# 新母系预选位置冻结

方向法与对数能量、局部几何平均分别共享 27.02、28.37 个位置。不复算的方向方案共执行 606 次换位。名单与直接设计在获取新起点逐位置频移之前锁定。高重合率提示可供三种方法区分的候选有限，不据此判定设计效果。下一步仅在各自名单内用实算频移重新配对。

[逐例](../../../runs/20261221/EXP-INV-632_202612210243/contrast.csv) · [冻结名单](../../../runs/20261221/EXP-INV-632_202612210243/shortlist.npz) · [摘要](../../../runs/20261221/EXP-INV-632_202612210243/verified.sha256)

[方案](../../../experiments/research/EXP-INV-632-新母系预选位置冻结.md) · [统计](../../../runs/20261221/EXP-INV-632_202612210243/metrics.json)
