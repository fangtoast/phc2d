---
title: EXP-INV-765 双换位方向校正分歧复核
summary: 35 个共同有效分歧起点上，方向校正的平均有符号频宽高于三种对照，保守开隙数同为 12。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-765
evidence_level: physical_validation
evidence_date: 2026-12-21
evidence_scope: 双换位方向校正分歧复核
dataset_scope: 正方晶格 B3–B4 TE，介电常数 1/8.9，固定两次换位，已见起点的 MPB 复核。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-765_202612210949
---

# 双换位方向校正分歧复核

在 120 个起点中，84 个四法选择相同，未补算。36 个分歧起点对应 73 个不同掩膜。field:214001460682 未满足共同有效条件。其余 35 个起点上，方向法相对线性、总量校正和禁止相邻的平均有符号频宽差分别为 39.54、39.65、54.47 个归一化频率百万分之一，98.3333% 区间分别为 [12.93,76.13]、[6.19,86.37]、[16.19,104.34]。

超过双方误差和的胜例分别为 0、1、2 个，无相应败例。组均值差的重抽区间未计求解器系统误差，尤其相对线性的比较尚无单例超出误差和。下一步在 740 的新干预中核对方向预测。

[分歧配对](../../../runs/20261221/EXP-INV-765_202612210949/paired.csv)

[逐例](../../../runs/20261221/EXP-INV-765_202612210949/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-765_202612210949/verified.sha256)

[方案](../../../experiments/research/EXP-INV-765-双换位方向校正分歧复核.md) · [统计](../../../runs/20261221/EXP-INV-765_202612210949/metrics.json)
