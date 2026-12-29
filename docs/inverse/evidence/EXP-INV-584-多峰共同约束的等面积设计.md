---
title: EXP-INV-584 多峰共同约束的等面积设计
summary: 五峰最小相对单峰平均增宽 0.000654，正宽从 24 增至 28，少于双峰的 29，整组未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-584
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 多峰共同约束的等面积设计
dataset_scope: 97 个已见起点，增去各 16 格，427 点 192 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-584_202612202303
---

# 多峰共同约束的等面积设计

五峰最小相对单峰改变了 41 个结构，新增 5 个正宽，同时丢失 1 个。平均第三带峰降低 0.000738，第四带谷降低 0.000085，净增宽 0.000654。对照如下，差值为五峰最小减该方法，单位为归一化频率的百万分之一，括号为配对 98.33% 区间。

| 方法 | 正宽数 | 平均带宽差 |
|---|---:|---:|
| 单峰自由 | 24 | 654 [387,947] |
| 五峰平均 | 25 | 636 [444,836] |
| 双峰最小 | 29 | 104 [10,242] |
| 五峰最小 | 28 | — |
| 五峰最小加接触代价 | 28 | −34 [−119,52] |

214001089967 的单峰终点为 −0.001453，五峰为 +0.002351；214001109056 则从 +0.000916 变为 −0.000819。双峰比五峰多一个正宽，故整组未通过。平均有符号宽度受益不能替代开隙计数。585 复核单峰和五峰全部终点，589 按预先冻结的四种方法独立检验，不依据此表改选主方法。

[逐例](../../../runs/20261220/EXP-INV-584_202612202303/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-584_202612202303/verified.sha256)

[方案](../../../experiments/research/EXP-INV-584-多峰共同约束的等面积设计.md) · [统计](../../../runs/20261220/EXP-INV-584_202612202303/metrics.json)
