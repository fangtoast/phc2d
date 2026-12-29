---
title: EXP-INV-425 交叉组合的模态选址
summary: 模态投影在四选一中选对三十一组，损失改善区间仍跨零
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-425
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 交叉组合的模态选址
dataset_scope: 423 已揭盲的 32 组等面积四选一，四点双网格开发回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-425_202612201103
---

# 交叉组合的模态选址

沿用 [423](EXP-INV-423-交换配对与近端频移衰减.md) 的四点位置。三法均有 32 组正宽。频率误差按 128 网格对照，宽度损失按 192 网格对照，单位均为归一化频率的百万分之一。

| 方法 | 组合频率平均绝对误差 | 平均宽度损失 | 选对 | 宽于原样 |
|---|---:|---:|---:|---:|
| 逐点频移相加 | 78.72 | 11.67 | 28 | 17 |
| 近端衰减 | 57.06 | 7.04 | 28 | 17 |
| 联合模态投影 | 9.32 | 0.11 | 31 | 18 |

投影相对两对照减少的宽度损失 97.5% 区间分别为 [−0.10,30.85]、[−0.10,20.24]，均未通过。14 组即使选择最优交换也不能超过原样。后续应保留原样，检查扩大候选池能否增大可获得的改善，再比较全区结果。此处未测试实际加速。

[逐项](../../../runs/20261220/EXP-INV-425_202612201103/choices.csv) · [核验](../../../runs/20261220/EXP-INV-425_202612201103/verified.sha256)

[方案](../../../experiments/research/EXP-INV-425-交叉组合的模态选址.md) · [统计](../../../runs/20261220/EXP-INV-425_202612201103/metrics.json)
