---
title: EXP-INV-752 固定换位数的交互选址复算
summary: 交互法推荐次数下换位选址改善，线性法推荐次数下未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-752
evidence_level: physical_validation
evidence_date: 2026-12-21
evidence_scope: 固定换位数的交互选址复算
dataset_scope: 120 个已见起点，新增 42 个 MPB 掩膜，四臂共同有效 117 个。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-752_202612210905
---

# 固定换位数的交互选址复算

固定交互法推荐次数时，交互选址较同次数线性法平均有符号频宽提高 61.18，97.5% 区间 [39.76,85.07]。117 个共同有效起点中 54 个用完全部换位，45 个选择不同，42 增 3 降。超过两侧误差和的明确胜负为 2 比 0。四臂保守开隙数均为 39。下文频宽差以归一化频率的百万分之一计。

固定线性法次数时，103 个起点用完全部换位，只有 4 个选择不同。平均差 1.88，区间 [0,4.95]。仅改变线性选址的换位数，平均差 1.38，区间 [−15.04,21.75]。两种推荐次数给选址留下的空间不同。765 将统一固定为两次换位，复核方向校正。

主例 214001576863 从七次线性改为四次线性，频宽从 0.007182 到 0.007833。四次交互达到 0.008108，同次数差 275.31 小于误差和 336.65。该例足以说明组合策略相对原线性改善，无法单独确认四次时换位置带来的优势。

[四臂配对](../../../runs/20261221/EXP-INV-752_202612210905/paired.csv)

[逐例](../../../runs/20261221/EXP-INV-752_202612210905/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-752_202612210905/verified.sha256)

[方案](../../../experiments/research/EXP-INV-752-固定换位数的交互选址复算.md) · [统计](../../../runs/20261221/EXP-INV-752_202612210905/metrics.json)
