---
title: EXP-INV-415 移动带边邻域调频
summary: 十八号固定与移动邻域同一终点，十一号移动方案漏失
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-415
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 移动带边邻域调频
dataset_scope: 397 四个误报起点，目标 0.49，128 有限元加密筛查
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-415_202612201030
---

# 移动带边邻域调频

共同复查点上的裕量如下，单位为归一化频率的百万分之一。旧方案为四点物理法。起点 2、11、19 的原误报来自另一覆盖策略。

| 起点 | 四点物理法 | 固定邻域 | 移动邻域 |
|---|---:|---:|---:|
| 18 | −3123 | 322 | 322 |
| 2 | 3867 | 6617 | 6617 |
| 11 | 1627 | 5696 | −152 |
| 19 | 1458 | 5246 | 3976 |

18 和 2 两法每一步的结构相同，移动法未满足严格胜出判据。11 在第三次修改开始相差 16 像素，选择前两法看到的第三带峰分别为 (0.25881, −0.015) 与 (0.27912, −0.015)。19 在第四次修改开始分歧。

18 的邻域方案在搜索点上裕量为 2472，补查后仅 322。与旧终点相比，净改动像素数从 145 变为 144，两者相差 97 个像素。交 [416](../../../experiments/research/EXP-INV-416-带边邻域调频全区复核.md) 复核全区，[417](../../../experiments/research/EXP-INV-417-十八号增减料与区内峰谷.md) 分离增减料组。

[终点](../../../runs/20261220/EXP-INV-415_202612201030/choices.csv) · [路径](../../../runs/20261220/EXP-INV-415_202612201030/diag.log) · [核验](../../../runs/20261220/EXP-INV-415_202612201030/diag.sha256)

[方案](../../../experiments/research/EXP-INV-415-移动带边邻域调频.md) · [统计](../../../runs/20261220/EXP-INV-415_202612201030/metrics.json)
