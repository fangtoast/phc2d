---
title: EXP-INV-470 邻接效应随介电反差的变化
summary: 两邻与一邻的归一化频降差从弱干预的 0.004 扩大到完整填充的 0.299。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-470
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 邻接效应随介电反差的变化
dataset_scope: B3–B4 的 78 组已知位置，256 网格固定波矢 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-470_202612201536
---

# 邻接效应随介电反差的变化

同一个空气格逐步换成介质时，一邻和两邻位置的频降逐渐分开。以原结构第三带峰位为准，把实算频降除以 256 网格初始场的一阶估计，再对 78 组取均值。反差进度按介电常数的对数计算。

| 反差进度 | 一邻归一化频降 | 两邻归一化频降 | 一邻局部能量占比相对原值 | 两邻局部能量占比相对原值 |
|---|---:|---:|---:|---:|
| 2% | 1.004 | 1.008 | 1.008 | 1.016 |
| 25% | 1.035 | 1.094 | 1.051 | 1.179 |
| 50% | 1.031 | 1.168 | 0.982 | 1.290 |
| 100% | 0.923 | 1.222 | 未计算 | 未计算 |

完整反差的两邻减一邻差为 0.299，双侧 97.5% 区间 [0.230, 0.370]。相对最弱干预增加 0.295，区间 [0.227, 0.365]。两项均有 54/78 组同向。这里按各位置原场分别归一化，与 464 直接用平均频降相除的 1.24 含义不同。

结果支持有限反差下局部场重新分布的解释。初始能量的粗网格误差不足以解释差异，其他几何因素仍可能影响结果。固定波矢的频降也不能直接推断全带隙增益。下一步在独立起点检验半程能量与归一化频降。

[逐例结果](../../../runs/20261220/EXP-INV-470_202612201536/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-470_202612201536/verified.sha256)

[方案](../../../experiments/research/EXP-INV-470-邻接效应随介电反差的变化.md) · [统计](../../../runs/20261220/EXP-INV-470_202612201536/metrics.json)
