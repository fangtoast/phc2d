---
title: EXP-INV-404 双峰临界结构开隙
summary: 双峰临界起点中联合预测降低四点降频遗憾，组合优化新增三次四点开隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-404
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双峰临界结构开隙
dataset_scope: 304 与 366 初筛未开隙的独立 71 个双峰临界起点，原样 128 网格，动作 192 网格四点有限元。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-404_202612200946
---

# 双峰临界结构开隙

在 71 个未参与拟合的起点上，模型在求解修改之前锁定选址。二十四选一时，[403](EXP-INV-403-四点竞争峰联合选址.md) 联合预测误选 12 次，只看原峰位误选 28 次。两者平均降频遗憾为 3.86 和 34.12，差值的起点配对 98.75% 区间为 [−55.17, −12.02]。22 个起点改善，一个退步。频率量以归一化频率的百万分之一计。

## 从降低峰值到打开带隙

每块可不改或选一对，四块共 2401 种组合。64 网格初筛时均无正宽，192 网格复算原样有一例正宽。下表中带隙宽度为第四带最低值减第三带最高值，负值表示重叠。

| 方法 | 平均增料像素 | 平均宽度 | 正宽 | 新增 | 丢失 |
|---|---:|---:|---:|---:|---:|
| 原样 | 0 | −6197 | 1 | 0 | 0 |
| 只压第三带 | 8 | −5811 | 2 | 2 | 1 |
| 固定原带边位置 | 6.62 | −5473 | 2 | 2 | 1 |
| 联合四点 | 4.42 | −5189 | 4 | 3 | 0 |

联合方法相对前三项的平均宽度增量 98.75% 区间为 [769, 1275]、[395, 922]、[190, 396]。四项主比较通过，但 67 个起点仍未开隙。新增的 11 和 42 在固定带边策略下也能开隙，仅 48 为联合方案独有，宽度约 171。

若只比较原第三带峰位和真实第四带谷值，联合相对固定的平均宽度差为 −623。重新取第三带最高值时，联合少损失 908，最终差为 +285。两法有 41 例增料数量不同，需用 [406](../../../experiments/research/EXP-INV-406-开隙选址与增料数量拆分.md) 分离数量和位置。四点阳性由 [405](../../../experiments/research/EXP-INV-405-临界开隙全区复核.md) 复核。

[逐项](../../../runs/20261220/EXP-INV-404_202612200946/choices.csv) · [分解](../../../runs/20261220/EXP-INV-404_202612200946/decompose.log) · [核验](../../../runs/20261220/EXP-INV-404_202612200946/decompose.sha256)

[方案](../../../experiments/research/EXP-INV-404-双峰临界结构开隙.md) · [统计](../../../runs/20261220/EXP-INV-404_202612200946/metrics.json)
