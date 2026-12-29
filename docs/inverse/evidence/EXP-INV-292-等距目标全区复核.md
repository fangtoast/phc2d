---
title: EXP-INV-292 等距目标全区复核
summary: 32 个起点上等距两侧的交换收益差区间跨零，未证实低侧更有利。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-292
evidence_level: physical_validation
evidence_date: 2026-12-20
evidence_scope: 等距目标全区复核
dataset_scope: 290 的 32 个起点、双侧等距目标、127 个不同结构
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-292_202612200110
---

# 等距目标全区复核

把目标放在起点四点带边中点上下各 0.025，允许交换相对禁交换的平均覆盖得分增益接近。127 个结构均通过全区数值检查。32 个起点均纳入配对。

| 口径 | 低侧增益 | 高侧增益 | 低减高及 95% 配对区间 |
|---|---:|---:|---|
| 名义 | 0.01131 | 0.00970 | 0.00161 [−0.01513, 0.01758] |
| 保守 | 0.01121 | 0.00970 | 0.00151 [−0.01504, 0.01700] |

在与 [288](EXP-INV-288-预留双频全区复核.md) 共同可判的 27 个起点上，固定目标与等距目标的名义收益差分别为 0.02690 和 0.00265。两者相减为 0.02425 [−0.00601, 0.06033]。保守差值为 0.03049 [−0.00252, 0.06829]。两个区间都跨零，无法确认距离改变是收益差缩小的原因，也不能断言两侧等效。[307](EXP-INV-307-全区交换收益的带边来源.md) 进一步分解上下带边贡献。

[方案](../../../experiments/research/EXP-INV-292-等距目标全区复核.md) · [全区结果](../../../runs/20261220/EXP-INV-292_202612200110/results.json) · [汇总](../../../runs/20261220/EXP-INV-292_202612200110/metrics.json) · [共同配对](../../../runs/20261220/EXP-INV-292_202612200110/paired.json)
