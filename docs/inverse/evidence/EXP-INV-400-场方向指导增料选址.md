---
title: EXP-INV-400 场方向指导增料选址
summary: 加入场方向信息后，开发组逐起点留一的二十四选一误选从九次降到三次。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-400
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 场方向指导增料选址
dataset_scope: 399 的 22 个开发起点，88 块，每块六个二点动作，四点第三带峰值。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-400_202612200931
---

# 场方向指导增料选址

以未修改结构的第三带峰位场为输入。等向回归使用两点能量总和、差异及相邻关系。方向回归再加入沿排列轴与垂直轴的能量差，对角项置零。22 折该项系数均负，范围为 −0.146 至 −0.111。带边移动平均绝对误差从 138 降至 112，单位为归一化频率的百万分之一。

| 任务 | 总能量误选 | 等向误选 | 方向误选 | 三法平均遗憾，同上单位 |
|---|---:|---:|---:|---|
| 每块六选一 | 65/88 | 34/88 | 9/88 | 172.7、81.9、1.8 |
| 每起点二十四选一 | 18/22 | 9/22 | 3/22 | 222.1、134.1、6.8 |

方向模型对总能量与等向模型的配对遗憾差，六选一的 98.75% 区间分别为 [−246, −106] 和 [−140, −34]，二十四选一为 [−317, −118] 和 [−264, −22]。四项均通过。二十四选一相对等向模型在八个起点改善，十四个持平。该比较只要求降低第三带峰值，未约束第四带和目标覆盖。

[401](../../../experiments/research/EXP-INV-401-冻结方向模型的跨起点验证.md) 在其他起点复验。[逐项选择](../../../runs/20261220/EXP-INV-400_202612200931/choices.csv) · [核验](../../../runs/20261220/EXP-INV-400_202612200931/verified.sha256)

[方案](../../../experiments/research/EXP-INV-400-场方向指导增料选址.md) · [统计](../../../runs/20261220/EXP-INV-400_202612200931/metrics.json)
