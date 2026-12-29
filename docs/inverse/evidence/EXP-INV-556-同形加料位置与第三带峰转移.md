---
title: EXP-INV-556 同形加料位置与第三带峰转移
summary: 同形线段未复现预设的两区切换，目标位置多数峰落在两区之间。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-556
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 同形加料位置与第三带峰转移
dataset_scope: 59410 两分支各 16 个新背景，四种左端连接的水平线段
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-556_202612202109
---

# 同形加料位置与第三带峰转移

第 7 行第 28 列起的线段在形状、交互分支分别只有 1/16、0/16 落入近峰区。其余 31 例落在纵坐标 0.28，处于两个预设区间之间。与其他三个位置相比，两个分支均未出现满足判据的远区到近区切换。

按第 7、10、16、8 行的顺序，近区峰减远区峰的平均频差在形状分支为 +510、+328、−112、−205，在交互分支为 +564、+328、−130、−234，单位为归一化频率的百万分之一。目标位置的平均带宽在两分支均为四者最高，但仍为负。

本次同时更换了对照形状和局部测点，不能直接把差异归因于某一项。557 将固定原掩膜复核采样影响。

[逐例](../../../runs/20261220/EXP-INV-556_202612202109/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-556_202612202109/verified.sha256)

[方案](../../../experiments/research/EXP-INV-556-同形加料位置与第三带峰转移.md) · [统计](../../../runs/20261220/EXP-INV-556_202612202109/metrics.json)
