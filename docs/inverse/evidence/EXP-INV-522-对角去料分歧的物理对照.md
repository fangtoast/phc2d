---
title: EXP-INV-522 对角去料分歧的物理对照
summary: 分带校正优于共用系数，尚未稳定超过禁止对角去料。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-522
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角去料分歧的物理对照
dataset_scope: B3–B4 TE，两批 166 个起点，830 步中的 110 个分歧，192 网格 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-522_202612201822
---

# 对角去料分歧的物理对照

在 830 个状态中，对 110 个有分歧的步骤重算三种选择，其余差值记零。下表是每个起点五步差值均值再按起点平均，单位为归一化频率的百万分之一。胜负只统计分歧步骤。

| 起点批次 | 分带校正相对 | 平均增宽 | 配对 98.75% 区间 | 胜 / 负 |
|---|---|---:|---:|---:|
| 494 | 禁止对角去料 | −0.18 | [−1.84, 1.02] | 7 / 8 |
| 511 | 禁止对角去料 | 0.76 | [−1.11, 2.89] | 15 / 17 |
| 494 | 共用系数 | 1.72 | [0.18, 3.56] | 13 / 2 |
| 511 | 共用系数 | 3.74 | [0.87, 7.09] | 43 / 14 |

相对共用系数，分歧步的第四带谷平均抬高 43.7 和 41.9，超过第三带峰同时升高的 5.3 和 9.4。相对禁止规则，两批的谷值反而降低，峰值也降低，两项效应相互抵消。四项比较未全部通过。

唯一步骤正宽增加来自 78995 第五步，宽度从 −1.01 变为 +19.10，禁止规则也得到同一结果。这里只支持 287 点 FEM 的单步差异。后续选址须保留禁止规则对照，并对临界开隙做全区验证。

[逐步](../../../runs/20261220/EXP-INV-522_202612201822/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-522_202612201822/verified.sha256)

[方案](../../../experiments/research/EXP-INV-522-对角去料分歧的物理对照.md) · [统计](../../../runs/20261220/EXP-INV-522_202612201822/metrics.json)
