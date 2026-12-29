---
title: EXP-INV-297 交换路径持续反超
summary: 固定双频首次落后的 11 例次步全部反超，10 例保持到第 24 步，拓宽带隙是主要线索。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-297
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 交换路径持续反超
dataset_scope: 两组同源起点各 64 个请求，四点 FEM 历史最佳覆盖带宽
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-297_202612200127
---

# 交换路径持续反超

| 目标 | 首次严格落后 | 下一步领先 | 最终领先 | 从下一步持续领先 |
|---|---:|---:|---:|---:|
| 固定双频 | 11 | 11 | 10 | 10 |
| 等距双向 | 15 | 12 | 11 | 9 |

每列均限定在首次分歧时完整策略落后于禁交换策略的请求。固定双频最终逆转的 10 例来自 9 个起点，都在紧接着的第二次等量交换反超。反超结构与禁交换路径截至该步的最佳结构相比，10 例绝对带宽均更大，中心都离目标更远。相对完整路径上一步，9 例由未覆盖变成覆盖，按带边数值拆分，单用半宽增加就足够，单用中心移近都不足。另 1 例此前已经覆盖。

例如起点 35 的 0.49 任务在第 2 步落后，第 3 步增加和去除各 32 个像素，半宽增加 0.004590，中心偏差减少 0.000046，裕量由 −0.002489 变成 0.002148。等距组 11 例最终逆转中，10 例反超动作为交换，另 1 例为减料。

两条路径在反超前已有不同的几何和场分布。以上是数值分解，尚不能归因于第二次交换本身。[298](../../../experiments/research/EXP-INV-298-两步交换交叉干预.md) 换一批起点，直接比较四种动作顺序。

[方案](../../../experiments/research/EXP-INV-297-交换路径持续反超.md) · [逐步差值](../../../runs/20261220/EXP-INV-297_202612200127/curves.csv) · [反超动作](../../../runs/20261220/EXP-INV-297_202612200127/reversals.csv) · [分母](../../../runs/20261220/EXP-INV-297_202612200127/denominators.json)
