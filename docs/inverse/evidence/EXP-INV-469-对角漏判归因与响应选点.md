---
title: EXP-INV-469 对角漏判归因与响应选点
summary: 对角五点的九次假正宽均漏第三带峰。末步前峰位选点降至六次，邻接校准无额外改善。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-469
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角漏判归因与响应选点
dataset_scope: 455 全区 MPB 对照 448 原法 78 个终点及最后一步的场，已知数据回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-469_202612201520
---

# 对角漏判归因与响应选点

九次误判中，全区 MPB 第三带峰比同求解器五点峰平均高 0.004321，第四带谷差均为零。五点 FEM 相对同位置 MPB 的宽度平均偏差为 +0.000045。漏掉第三带峰是主要误差来源。

在全部 78 组中保留四个高对称点，比较第五点的选法。使用设计时已有的场，不计为从零获得场的成本。

| 第五点依据 | 宽度平均绝对误差 | 假正宽 |
|---|---:|---:|
| 初始对角方向 | 0.001740 | 9 |
| 原峰邻域中心 | 0.001161 | 7 |
| 末步前邻域最高点 | 0.001040 | 6 |
| 末步一阶场预测 | 0.001032 | 6 |
| 叠加两邻增料校准 | 0.001032 | 6 |

五种方法未出现假负宽。校准相对未校准场的误差降幅区间上端为零，未通过校准增益判据。已知轨迹中的峰位有助于复查，不足以覆盖任意区内峰。

[九组误差分解](../../../runs/20261220/EXP-INV-469_202612201520/miss.csv) · [逐例对照](../../../runs/20261220/EXP-INV-469_202612201520/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-469_202612201520/verified.sha256)

[方案](../../../experiments/research/EXP-INV-469-对角漏判归因与响应选点.md) · [统计](../../../runs/20261220/EXP-INV-469_202612201520/metrics.json)
