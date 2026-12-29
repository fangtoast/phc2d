---
title: EXP-INV-448 对角竞争预警与新结构设计
summary: 新起点上对角点反超预警通过，三法各有 40 个正宽，设计优势未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-448
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角竞争预警与新结构设计
dataset_scope: 447 全部 78 个新起点，278 点 FEM 复核
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-448_202612201321
---

# 对角竞争预警与新结构设计

原样中 20 个起点的指定对角点已达到或超过四点峰，另列。其余 58 个中，预警组 4/8 发生反超，对照组 1/50，单侧 Fisher 检验 p = 0.000776。预警命中 5 次反超中的 4 次，漏掉种子 107401。这里跟踪的是原样两对角点中第三带较高的那个点，反超四点峰不代表成为全区峰。

三个方法各有 40 个正宽，均为相对原样新增，局部假正宽各 5 个。对角法相对原法与轴向法的平均宽度增量分别为 0.000034 和 0.000037，两个 97.5% 区间均跨零。预警通过，设计优势未通过。原法与对角法的终点仅 6 个不同。

[455](../../../experiments/research/EXP-INV-455-新起点对角预警全区复核.md) 用全区 MPB 核查预警和设计结果。[452](../../../experiments/research/EXP-INV-452-新起点更新峰位续搜.md) 另行检验中途更新峰位。

[逐例结果](../../../runs/20261220/EXP-INV-448_202612201321/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-448_202612201321/verified.sha256)

[方案](../../../experiments/research/EXP-INV-448-对角竞争预警与新结构设计.md) · [统计](../../../runs/20261220/EXP-INV-448_202612201321/metrics.json)
