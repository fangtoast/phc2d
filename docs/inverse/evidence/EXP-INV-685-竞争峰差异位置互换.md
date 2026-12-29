---
title: EXP-INV-685 竞争峰差异位置互换
summary: 574974 一对位置互换足以改变两个固定峰的次序，最大带宽增益出现在另一对。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-685
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 竞争峰差异位置互换
dataset_scope: 517466 与 574974 的四峰、五峰端点，B3–B4 TE 正方晶格 1/8.9。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-685_202612210605
---

# 竞争峰差异位置互换

固定六处波矢逐对互换。517466 每端 17 对，574974 每端 50 对，四个端点的频率与 682 一致。坐标按零起始行、列，频差指附加峰减原峰，变化量单位为归一化频率百万分之一。

| 起点与出发方案 | 频差绝对变化最大的位置互换 | 频差变化 | 固定点带宽增益最大的位置互换 | 带宽增量 |
|---|---|---:|---|---:|
| 517466 四峰 | (58,53) → (0,16) | +48.20 | (23,14) → (21,13) | +120.64 |
| 517466 五峰 | (0,16) → (58,53) | −26.03 | (36,53) → (36,52) | +122.72 |
| 574974 四峰 | (51,52) → (5,28) | −464.85 | (49,52) → (9,34) | +276.22 |
| 574974 五峰 | (5,28) → (51,52) | +749.00 | (44,9) → (51,52) | +279.43 |

这些互换均移动新增介质，保持总量不变。574974 五峰出发的第一项把两点频差由 −711.01 变为 +37.99，但另一处已测峰更高。两个固定点的相对次序不足以判断全局带边，686 将在全区检查这些选择。

[逐对响应](../../../runs/20261221/EXP-INV-685_202612210605/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-685_202612210605/verified.sha256)

[方案](../../../experiments/research/EXP-INV-685-竞争峰差异位置互换.md) · [统计](../../../runs/20261221/EXP-INV-685_202612210605/metrics.json)
