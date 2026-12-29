---
title: EXP-INV-309 沿途场更新与带边响应
summary: 沿途更新场并重选极值的平均误差最低，等距组未通过全部比较。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-309
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 沿途场更新与带边响应
dataset_scope: 308 的两组已选路径
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-309_202612200206
---

# 沿途场更新与带边响应

逐步累积各波矢位置的相对频移，再估算终点带边。等距组中，仅终点面积、叠加冻结场并重选极值、更新场但固定极值、更新场且重选极值的平均绝对误差依次为 0.0020206、0.0020539、0.0020159、0.0018667。最后一种相对冻结场的差值区间为 [−0.0004284, 0.0000647]。固定目标组对应 0.0037592、0.0035730、0.0031732、0.0027498。

这里用到了搜索过程中的场，尚不能推断能节约求解。下一步固定第二步动作，只改变预测使用的场。

[方案](../../../experiments/research/EXP-INV-309-沿途场更新与带边响应.md) · [汇总](../../../runs/20261220/EXP-INV-309_202612200206/metrics.json) · [逐例](../../../runs/20261220/EXP-INV-309_202612200206/cases.csv)
