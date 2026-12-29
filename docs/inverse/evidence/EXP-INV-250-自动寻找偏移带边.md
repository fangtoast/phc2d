---
title: EXP-INV-250 自动寻找偏移带边
summary: 三种 44 点方案均误判母系 23 的目标覆盖。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-250
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 自动寻找偏移带边
dataset_scope: 227 的 64 个开发终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-250_202612192206
---

# 自动寻找偏移带边

62 个通过双重数值检查的终点中，四点法有 8 个带边漏差超过 0.0005。增加 40 点后，均匀、固定近邻、单轮自适应分别剩 4、5、4 个。

三种加点策略仍把母系 23 的完整方法终点判为覆盖。下一步把追加测点分轮分配，每轮更新带边位置。

[方案](../../../experiments/research/EXP-INV-250-自动寻找偏移带边.md) · [逐例](../../../runs/20261219/EXP-INV-250_202612192206/cases.csv) · [统计](../../../runs/20261219/EXP-INV-250_202612192206/metrics.json) · [核验](../../../runs/20261219/EXP-INV-250_202612192206/verification.log)
