---
title: EXP-INV-508 移峰后增料与去料的交叉干预
summary: 去料选址在两批多数起点增宽，但未证实去料主导，增料的平均贡献反而较大。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-508
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 移峰后增料与去料的交叉干预
dataset_scope: 两批 B3–B4 TE 各 15 个中途移峰起点，60 个混合终点的 287 点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-508_202612201659
---

# 移峰后增料与去料的交叉干预

两批按两种背景平均的去料贡献分别为 551 和 607，增料分别为 747 和 807，单位为归一化频率的百万分之一。去料有正贡献分别为 15 和 14 例，但两批各仅 6 例超过增料。去料减增料的配对 95% 区间分别为 [−572, 180] 和 [−593, 192]，未通过主导判据。两批交互均值区间也跨零。

111049 的去料贡献为 2026，增料仅 648。64229 则分别为 695 和 2322。13149 单独替换任一部分均未开隙，合用时为 +1196。507 的冻结场投影低估了增料作用。应同时比较两类选址对竞争峰和谷的变化，不用单一方向替代等面积优化。

[交叉终点](../../../runs/20261220/EXP-INV-508_202612201659/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-508_202612201659/verified.sha256)

[方案](../../../experiments/research/EXP-INV-508-移峰后增料与去料的交叉干预.md) · [统计](../../../runs/20261220/EXP-INV-508_202612201659/metrics.json)
