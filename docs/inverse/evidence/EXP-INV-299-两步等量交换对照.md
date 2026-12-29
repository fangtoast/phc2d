---
title: EXP-INV-299 两步等量交换对照
summary: 每步固定修改 32 或 64 个像素时，连续交换均提高平均覆盖得分，覆盖数量未稳定增加。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-299
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 两步等量交换对照
dataset_scope: 32 个起点、双频、两档等量干预，四点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-299_202612200133
---

# 两步等量交换对照

S 是等量增减，U 是单向增料或减料。两步每步修改同样多的像素。得分取共同搜索前缀和两步中的最佳覆盖相对带宽，未覆盖为零。

| 每步像素数 | 路径 | 平均得分 | 曾覆盖数 | 末步覆盖数 |
|---|---|---:|---:|---:|
| 32 | SS | 0.05770 | 55 | 52 |
| 32 | SU | 0.05476 | 57 | 57 |
| 32 | US | 0.05277 | 57 | 57 |
| 32 | UU | 0.05192 | 56 | 56 |
| 64 | SS | 0.06764 | 58 | 54 |
| 64 | SU | 0.06126 | 58 | 54 |
| 64 | US | 0.05849 | 57 | 55 |
| 64 | UU | 0.05721 | 55 | 54 |

两档 SS 相对三个对照的平均得分差均通过预设检查。相对 UU，32 像素档 50 胜 5 负 9 平，均差 0.00578，99.375% 配对区间 [0.00357,0.00804]。64 像素档 56 胜 1 负 7 平，均差 0.01042，区间 [0.00764,0.01352]。末步 SS 在两档各有 55/64 例带隙更宽，但中心更接近目标的只有 19 和 15 例。

交换交互差在 32 档为 0.00210，区间跨零。64 档为 0.00511，区间 [0.00101,0.00949]。与 [298](EXP-INV-298-两步交换交叉干预.md) 自选修改量时的负值不同，不能概括成普遍协同。两步改动位置可重叠，64 档 SS 和 UU 末步相对分歧前平均改变 123.34 和 119.03 个像素。

按起点重建权重矩阵独立重算了八项区间。样本来自策略首次选择交换的位置。下一步 [300](../../../experiments/research/EXP-INV-300-等量两步全区验证.md) 检验两种极端路径的四点推荐能否保留全区优势。

[方案](../../../experiments/research/EXP-INV-299-两步等量交换对照.md) · [配对](../../../runs/20261220/EXP-INV-299_202612200133/cases.csv) · [汇总](../../../runs/20261220/EXP-INV-299_202612200133/metrics.json) · [复算](../../../runs/20261220/EXP-INV-299_202612200133/paired_check.json)
