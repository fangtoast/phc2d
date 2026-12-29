---
title: EXP-INV-403 四点竞争峰联合选址
summary: 联合峰位在 96 个已知起点上改对四次、改错一次，对同模型原峰位的优势未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-403
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 四点竞争峰联合选址
dataset_scope: 399 拟合，401 和 402 的 96 个开发回放起点，2304 个二点增料方案。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-403_202612200945
---

# 四点竞争峰联合选址

用四个波矢各自的原场预测增料引起的频率下降，再取修改后的最高频率。与同一响应模型仅压低原峰位相比，[402](EXP-INV-402-弱轴选址的方向性边界.md) 起点 20 的区域 1、2 都由块内动作 5 改选为 4，符合 192 网格排序。二十四选一也由动作 5 改为实算最优的 10。

| 二十四选一 | 误选次数 | 平均遗憾，归一化频率的百万分之一 |
|---|---:|---:|
| 原峰位响应 | 12/96 | 4.14 |
| 401 方向模型 | 15/96 | 14.82 |
| 弱轴内能量最高 | 19/96 | 14.32 |
| 四点联合 | 9/96 | 1.81 |

对原峰位模型，联合预测改对 4 次，在 401 起点 33 改错 1 次。遗憾差的 98.33% 区间为 [−6.733, 0.0064]，未通过预设判据。对后两项基线，区间分别为 [−36.29, −0.78] 和 [−24.57, −3.08]。修改前后按 192 网格最大值位置判断，140 个换位中预测到 127 个，误报 1 个。近简并时位置变化可能只有很小的频率影响。

下一步用 [404](../../../experiments/research/EXP-INV-404-双峰临界结构开隙.md) 在未见动作上检验降频和开隙。[逐项](../../../runs/20261220/EXP-INV-403_202612200945/choices.csv) · [核验](../../../runs/20261220/EXP-INV-403_202612200945/verified.sha256)

[方案](../../../experiments/research/EXP-INV-403-四点竞争峰联合选址.md) · [统计](../../../runs/20261220/EXP-INV-403_202612200945/metrics.json)
