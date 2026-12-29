---
title: EXP-INV-507 移峰选址的几何与场分解
summary: 两批冻结场投影均指向去料选址，尚不能准确预测单例增宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-507
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 移峰选址的几何与场分解
dataset_scope: 505 的两批各 15 个移峰起点，中点 FEM 场与终点 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-507_202612201657
---

# 移峰选址的几何与场分解

开发和复核两批的平均去料投影分别为 893 和 1111，增料仅为 28 和 41。中点时有三或四个正交介质邻格的去料位置分别贡献 773 和 983，均以归一化频率的百万分之一计。两批均有 12/15 例投影为正，与 MPB 实算增宽的相关系数仅为 0.37 和 0.39。

111049 和 13149 的上述去料分量为 2904 和 3425，64229 仅为 771。64229 固定终点的带重叠为 3249，实际增宽 2968 仍不足以明确开隙。投影同时受位置数量与场强影响，不能归因为邻格数本身。508 先交换增料与去料集合，再决定是否细分局部几何。

[逐例](../../../runs/20261220/EXP-INV-507_202612201657/contrast.csv) · [逐格](../../../runs/20261220/EXP-INV-507_202612201657/sites.csv) · [核验](../../../runs/20261220/EXP-INV-507_202612201657/verified.sha256)

[方案](../../../experiments/research/EXP-INV-507-移峰选址的几何与场分解.md) · [统计](../../../runs/20261220/EXP-INV-507_202612201657/metrics.json)
