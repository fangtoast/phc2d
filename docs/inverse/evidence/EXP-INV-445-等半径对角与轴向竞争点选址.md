---
title: EXP-INV-445 等半径对角与轴向竞争点选址
summary: 对角选址减少局部误判，三法加密后均为 29 个正宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-445
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等半径对角与轴向竞争点选址
dataset_scope: 438 的 48 组开发起点，278 点 FEM 复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-445_202612201314
---

# 等半径对角与轴向竞争点选址

原法、等半径轴向法、对角法的局部假正宽分别为 4、4、2 例。统一加密后，三法均有 29 个正宽，逐例开隙判定相同。相对原法，轴向法改变了 1 个终点，对角法改变了 5 个。

对角法相对原法和轴向法的平均宽度增量分别为 0.000126、0.000135，97.5% 区间分别为 [0.000012, 0.000313]、[0.000019, 0.000324]。排除启发选点的四例后平均增量为 0.000070、0.000080。正宽数未增加，未通过联合判据。新起点上的预警与设计效果由 448 分别检验。

[逐例对照](../../../runs/20261220/EXP-INV-445_202612201314/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-445_202612201314/verified.sha256)

[方案](../../../experiments/research/EXP-INV-445-等半径对角与轴向竞争点选址.md) · [统计](../../../runs/20261220/EXP-INV-445_202612201314/metrics.json)
