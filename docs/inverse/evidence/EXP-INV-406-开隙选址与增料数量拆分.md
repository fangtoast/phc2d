---
title: EXP-INV-406 开隙选址与增料数量拆分
summary: 固定增料数量后四档联合选址平均带隙宽度均提升，原总差约 37% 来自选址。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-406
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 开隙选址与增料数量拆分
dataset_scope: 404 相同 71 起点，两种评分与五档数量，去重 497 个结构，237 项新算。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-406_202612200953
---

# 开隙选址与增料数量拆分

[404](EXP-INV-404-双峰临界结构开隙.md) 中联合优化与固定原带边位置相比，平均少增约 2.2 个像素。将两法约束到相同数量，比较 192 网格四点第四带最低频率减第三带最高频率。负宽度表示频带重叠，增量为正也可能仍有重叠。

| 增料像素 | 联合减固定的平均宽度差及配对 98.75% 区间 | 改善 / 退步 | 正宽数，固定 / 联合 |
|---|---:|---:|---:|
| 2 | 50 [23, 82] | 19 / 1 | 1 / 2 |
| 4 | 90 [48, 138] | 31 / 4 | 1 / 2 |
| 6 | 95 [55, 140] | 38 / 3 | 2 / 3 |
| 8 | 140 [88, 199] | 43 / 3 | 2 / 3 |

单位为归一化频率的百万分之一。四档均通过。固定两法原先分别选择的数量，各算一次切换选址评分的收益并取平均，得到 106.4。固定两种选址评分，各算一次更换数量的收益并取平均，得到 178.1。两者对应原平均差 284.5 的 37.4% 和 62.6%。这是本批数据的对称分摊，交互作用由两项平分。

等量选址收益在四档均可见，但每档仅多一个正宽结构。后续需核对全区带边，区分局部频带重叠减小和完整开隙。

[逐项](../../../runs/20261220/EXP-INV-406_202612200953/choices.csv) · [核验](../../../runs/20261220/EXP-INV-406_202612200953/verified.sha256)

[方案](../../../experiments/research/EXP-INV-406-开隙选址与增料数量拆分.md) · [统计](../../../runs/20261220/EXP-INV-406_202612200953/metrics.json)
