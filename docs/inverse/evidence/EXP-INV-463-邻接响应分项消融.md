---
title: EXP-INV-463 邻接响应分项消融
summary: 删去增料点异相邻数会提高频移误差，减料点和共同改动邻数未见同等证据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-463
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 邻接响应分项消融
dataset_scope: 462 相同的 19 组拟合和 78 组开发评价
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-463_202612201458
---

# 邻接响应分项消融

完整模型的同点频移平均绝对误差为 0.000924。每次删项均重新拟合。下表为删项后误差变化，单位为归一化频率的百万分之一。

| 删去的特征 | 平均变化 | 配对 98.75% 区间 |
|---|---:|---:|
| 增减料点的异相邻数 | +37.2 | [1.9, 76.9] |
| 共同改动邻数 | −5.1 | [−12.5, 2.2] |
| 仅增料点的异相邻数 | +36.5 | [1.3, 76.6] |
| 仅减料点的异相邻数 | +1.3 | [−1.1, 3.8] |

增料点周围已有的介质数量提供了额外预测信息，主要表现为第三带误差降低。各模型均得到 60 个正宽。下一步按原场能量匹配增料位置，单独改变一格，检验这一关联能否在物理干预中复现。

[逐例](../../../runs/20261220/EXP-INV-463_202612201458/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-463_202612201458/verified.sha256)

[方案](../../../experiments/research/EXP-INV-463-邻接响应分项消融.md) · [统计](../../../runs/20261220/EXP-INV-463_202612201458/metrics.json)
