---
title: EXP-INV-572 分散选址的场响应代价
summary: 分散选址的场响应损失随交换量扩大，16 对时已超过固定点残差补偿
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-572
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 分散选址的场响应代价
dataset_scope: 569 的 73 个困难起点，补峰自由与分散的七点 FEM 对比
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-572_202612202208
---

# 分散选址的场响应代价

在原峰位与谷位计算选址收益，再把七点内带边换位的影响单独列出。表中为补峰自由减补峰分散，单位是归一化频率的百万分之一。正数有利于自由选址。

| 交换对数 | 线性预测差 | 固定点残差差 | 极值重选修正 | 实算总差 |
|---|---:|---:|---:|---:|
| 2 | 17 | −61 | 16 | −28 |
| 4 | 105 | −216 | 25 | −87 |
| 8 | 363 | −547 | 49 | −135 |
| 16 | 1125 | −994 | 93 | 224 |

16 对时，三项配对 98.33% 区间分别为 942 至 1323、−1310 至 −694、−56 至 258。自由选址能保留高分位置，线性预测优势由选点规则决定。实际收益比预测小，固定点残差差主要来自第四带谷（−799），其余来自第三带峰（−195）。重选项仅在第三带出现，区间跨零。

自由选址的同相四邻接触边数均值从 0.33 增至 9.92。残差含网格和场近似误差，还不能解释为接触的独立作用。下一步可在相近线性分数下改动第四带高响应区域的接触关系，检验是否仍有稳定损失。

[逐例](../../../runs/20261220/EXP-INV-572_202612202208/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-572_202612202208/verified.sha256)

[方案](../../../experiments/research/EXP-INV-572-分散选址的场响应代价.md) · [统计](../../../runs/20261220/EXP-INV-572_202612202208/metrics.json)
