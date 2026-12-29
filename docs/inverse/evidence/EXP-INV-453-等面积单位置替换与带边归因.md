---
title: EXP-INV-453 等面积单位置替换与带边归因
summary: 36 号筛得两个增料与五个减料位置，六组有候选，未证明多位置组合有效。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-453
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等面积单位置替换与带边归因
dataset_scope: 444 的八个不同终点组，1663 对正反替换，已知带边点 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-453_202612201405
---

# 等面积单位置替换与带边归因

36 号增料的 196 对搭配中，49 对正反两向宽度都改善超过 0.000001，7 对都变差。减料的 121 对中，79 对两向改善，1 对两向变差。其余未达到同向判据。按零起始行列，增料 (14,50) 的 14 个搭配全部两向改善，(10,51) 为 13/14。减料 (36,27)、(60,46) 均为 11/11，(33,36)、(34,33)、(35,30) 均为 10/11。

在同类搭配至少四个、至少四分之三两向改善的条件下，2、3、27、32、34、36 号有候选，17 号搭配数不足，25 号没有位置达到比例要求。有限点复用两套已知终点峰谷，无法排除新的极值换位。多个入选位置能否合用由 [457](../../../experiments/research/EXP-INV-457-候选位置组合加密检验.md) 检验。

[位置](../../../runs/20261220/EXP-INV-453_202612201405/positions.csv) · [逐对结果](../../../runs/20261220/EXP-INV-453_202612201405/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-453_202612201405/verified.sha256)

[方案](../../../experiments/research/EXP-INV-453-等面积单位置替换与带边归因.md) · [统计](../../../runs/20261220/EXP-INV-453_202612201405/metrics.json)
