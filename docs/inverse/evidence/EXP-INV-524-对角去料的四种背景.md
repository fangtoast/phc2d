---
title: EXP-INV-524 对角去料的四种背景
summary: 固定对角位置后，周围两格的材料分布会系统性改变第四带非加性，52034 的残差翻转。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-524
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 对角去料的四种背景
dataset_scope: 523 的 68 个对角格对，四种局部背景，固定原样波矢的双网格 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-524_202612201833
---

# 对角去料的四种背景

另两格均为介质时，相对均为空气，第四带双格残差在 192 网格两批平均增加 86.3 和 73.2，在 256 网格增加 92.7 和 81.4。两种单介质背景的平均残差相比两种均匀背景的均值，分别低 29.0、32.8、24.4 和 28.3。单位均为归一化频率的百万分之一。八个配对 99.375% 区间均排除零，达到两项背景判据。

52034 在均空气、原状、互换、均介质下的残差依次为 −8.9、+4.7、+27.9、+64.5（256 网格）。192 网格同样由负转正。仅互换另外两格时，第一批的平均差区间跨零，第二批为负。不能仅按对角接触给定统一修正。

本次改变了局部材料量和连接方式，且固定原晶胞的波矢。525 将进一步检查局部场方向能否在背景分类之外解释差异。

[逐对](../../../runs/20261220/EXP-INV-524_202612201833/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-524_202612201833/verified.sha256)

[方案](../../../experiments/research/EXP-INV-524-对角去料的四种背景.md) · [统计](../../../runs/20261220/EXP-INV-524_202612201833/metrics.json)
