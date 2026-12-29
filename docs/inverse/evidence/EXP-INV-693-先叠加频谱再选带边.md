---
title: EXP-INV-693 先叠加频谱再选带边
summary: 逐点叠加频率恢复两种换位的排序，粗网格仍高估带宽。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-693
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 先叠加频谱再选带边
dataset_scope: 574974 两种换位的已见单例，688 的 192 FEM 频率回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-693_202612210633
---

# 先叠加频谱再选带边

直接相加带宽选择撤销 (5,28)，逐波矢相加频率后再取带边选择撤销 (44,9)，后者与完整离散计算一致。相对完整计算的带宽误差如下，单位为归一化频率的百万分之一，先列 (5,28)，再列 (44,9)。

| 测点 | 带宽相加 | 频率相加 |
|---|---|---|
| 1516 个共同点 | +247.18 / −42.35 | +14.36 / +15.23 |
| 33×33 | +1377.36 / +1090.09 | +1145.46 / +1147.59 |
| 共同点加原样及单独修改的峰谷 | +230.62 / −58.91 | +1.98 / +1.03 |

主比较通过。33×33 的第二个方案误差更大，未通过。单独修改的峰谷能补充重要测点，组合臂细化位置只用于最终评价。下一步在相同候选和观测成本下检查更多起点的选择差异。

[逐项](../../../runs/20261221/EXP-INV-693_202612210633/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-693_202612210633/verified.sha256)

[方案](../../../experiments/research/EXP-INV-693-先叠加频谱再选带边.md) · [统计](../../../runs/20261221/EXP-INV-693_202612210633/metrics.json)
