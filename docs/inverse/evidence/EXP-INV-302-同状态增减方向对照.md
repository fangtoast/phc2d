---
title: EXP-INV-302 同状态增减方向对照
summary: 增减等权后，连续交换的额外扩宽优势在两档都反转。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-302
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 同状态增减方向对照
dataset_scope: 32 个起点双目标、三状态两档，共 384 组四点 FEM 对照
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-302_202612200143
---

# 同状态增减方向对照

固定单向动作的方向权重后，没有观察到交换的连续增益。对每个状态计算交换比单向动作多扩宽多少，再比较第一步交换后与第一步单向后的差值。正数表示先交换会放大第二次交换的相对收益。

| 每步修改像素 | 原策略 | 只增料 | 只减料 | 增减等权及 97.5% 配对区间 |
|---|---:|---:|---:|---:|
| 32 | 0.001571 | −0.000840 | −0.000182 | −0.000511 [−0.000877, −0.000194] |
| 64 | 0.003207 | −0.001490 | −0.000299 | −0.000894 [−0.001221, −0.000576] |

原策略按目标选方向，改变了单向对照的构成。上述结果限制的是连续两步的交互解释。[299](EXP-INV-299-两步等量交换对照.md) 的实际路径得分差仍成立。64 像素档先交换后，减料和交换平均带宽分别为 0.03279 和 0.03178，覆盖得分却分别为 0.03486 和 0.06612。需要把中心偏移与带宽分开。

同一掩膜复用已有谱，M9 补算 383 个不同晶胞。WSL 重新核对原动作、方向、面积及谱形。结果限于四点和已选分歧状态。

[方案](../../../experiments/research/EXP-INV-302-同状态增减方向对照.md) · [逐例](../../../runs/20261220/EXP-INV-302_202612200143/cases.csv) · [汇总](../../../runs/20261220/EXP-INV-302_202612200143/metrics.json)
