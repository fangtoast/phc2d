---
title: EXP-INV-625 无训练筛选的组合重搜
summary: 方向法的平均宽度超过两种无训练对照，但比逆介电常数规则少一个正宽终点。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-625
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 无训练筛选的组合重搜
dataset_scope: 624 的 74 个已见起点，192 FEM，复用 620 与 622 并新算 76 个结构
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-625_202612210230
---

# 无训练筛选的组合重搜

对数能量、逆介电常数相对变化、方向模型的平均有符号宽度分别为 −1805、−2156、−1783，正宽数为 28、30、29。方向法对前两者的均值差分别为 21.98 和 372.33，配对 97.5% 区间 [7.05,38.20]、[295.57,453.01]。单位为归一化频率百万分之一。均值比较通过，正宽判据未通过。

两处正负差异均在零附近。203741 的三种宽度依次为 −21、207、169。288541 为 −248、49、−248。后者说明按平均宽度排序不能代替按成功数排序。已有终点和新终点使用不同的局部细化坐标，630 用 MPB 复核。M9 本轮分配 76.18 核时。

[终点对照](../../../runs/20261221/EXP-INV-625_202612210230/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-625_202612210230/verified.sha256)

[方案](../../../experiments/research/EXP-INV-625-无训练筛选的组合重搜.md) · [统计](../../../runs/20261221/EXP-INV-625_202612210230/metrics.json)
