---
title: EXP-INV-319 独立极值选点验证
summary: 四点内 B3 极值定位损失降低，B4 未改善。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-319
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 独立极值选点验证
dataset_scope: 317 同一批 32 个独立起点和 2959 个集中动作
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-319_202612200232
---

# 独立极值选点验证

冻结模型在 [317](EXP-INV-317-集中选址与邻域独立验证.md) 的同一批动作中，从 Γ、X、Y、M 选出修改后的极值位置。损失为所选位置与四点内实际极值的频差，按六组等权，单位为归一化频率的百万分之一。

| 带边 | 仅能量 | 完整邻域 | 差值的 97.5% 区间 | 实际转移中检出数（能量 / 邻域） |
|---|---:|---:|---:|---:|
| B3 最高 | 58.72 | 46.36 | [−23.74, −3.85] | 302 / 310，共 373 |
| B4 最低 | 1.98 | 1.98 | [0, 0] | 4 / 4，共 4 |

B3 选点损失降低约 21%，误报从 28 降到 27。只加介质占比的损失为 47.11，只加同向邻域为 57.70。B4 超过 0.0005 的转移仅 4 次，误报从 4 增至 6。四点比较无法检验 774 一类四点外极值。下一步检查 B3 选点改善是否发生在会改变动作选择的候选上。

[逐动作选点](../../../runs/20261220/EXP-INV-319_202612200232/points.csv)

[方案](../../../experiments/research/EXP-INV-319-独立极值选点验证.md) · [汇总](../../../runs/20261220/EXP-INV-319_202612200232/metrics.json)
