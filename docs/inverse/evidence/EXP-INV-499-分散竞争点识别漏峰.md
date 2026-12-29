---
title: EXP-INV-499 分散竞争点识别漏峰
summary: 分散选取峰谷仍漏掉 6297 并引入新假阳性
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-499
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 分散竞争点识别漏峰
dataset_scope: 两批共 145 个起点，三组终点的十三点 FEM 回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-499_202612201642
---

# 分散竞争点识别漏峰

从中途频谱分散选点，452、468、478 三个分支的平均宽度高估由 393、331、350 降至 272、251、214，单位为归一化频率的百万分之一。三组差值区间均跨零，假阳性分别从 1、2、2 变为 2、3、2。

6297 的第三带形状校正终点在原十三点上宽度为 0.004298，分散点上为 0.002970，287 点上为 −0.000161。中途可见的竞争点在 (3/33, 4/33)，终点限制位置在 (2/33, 4/33)，距离仅 1/33，小于分散选点半径。500 检验保留主峰邻域并补充竞争点邻域。

[逐例](../../../runs/20261220/EXP-INV-499_202612201642/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-499_202612201642/verified.sha256)

[方案](../../../experiments/research/EXP-INV-499-分散竞争点识别漏峰.md) · [统计](../../../runs/20261220/EXP-INV-499_202612201642/metrics.json)
