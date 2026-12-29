---
title: EXP-INV-286 缺口选址排序预警
summary: 两种预警均错过唯一一次排序翻转。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-286
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 缺口选址排序预警
dataset_scope: 31 个母系的 42 个新配对
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-286_202612200033
---

# 缺口选址排序预警

四点至 44 点的相对变化与直接选最小胜负间距均复核 11 对，都漏掉唯一一次错误，剩余带宽损失 0.00019515，未超过保守界。含重复的 45 对中各复核 12 对，结论相同。错误太少，暂不采用新预警规则。

[方案](../../../experiments/research/EXP-INV-286-缺口选址排序预警.md) · [配对](../../../runs/20261220/EXP-INV-286_202612200033/cases.csv) · [汇总](../../../runs/20261220/EXP-INV-286_202612200033/metrics.json)
