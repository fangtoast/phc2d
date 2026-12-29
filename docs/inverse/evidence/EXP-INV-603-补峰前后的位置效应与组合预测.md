---
title: EXP-INV-603 补峰前后的位置效应与组合预测
summary: 共同网格使 21 对换位中的同向对数由 4 增至 18，加性预测误差显著缩小。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-603
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 补峰前后的位置效应与组合预测
dataset_scope: 269260 同一母体 10 处分歧位置形成的 120 种组合
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-603_202612210023
---

# 补峰前后的位置效应与组合预测

以所有背景差值严格同号计，补峰前后为 4 和 18 对；再要求差值绝对值大于 0.00001 时为 4 和 14 对。六对的均值方向翻转。将 (12,41) 的增料移到 (37,14)，40 个背景下宽度变化均在 −0.000234 至 −0.000217 之间。X 处第三带平均降低 0.000080，内部峰平均升高 0.000152，M 谷平均降低 0.000074。只看 X 会把这一换位的平均增益判断成微弱正值。

逐组合留一的加性模型宽度平均绝对误差从 0.000296 降至 0.00000426，对应均值预测为 0.000337 和 0.0000924。补峰后最大绝对误差 0.0000157。在本例中，漏峰放大了表观的背景依赖。此结论限相同位置集和同一母体。604 检查在其他位置上把多次单独换位的逐点频移相加能否指导设计。

[逐对](../../../runs/20261221/EXP-INV-603_202612210023/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-603_202612210023/verified.sha256)

[方案](../../../experiments/research/EXP-INV-603-补峰前后的位置效应与组合预测.md) · [统计](../../../runs/20261221/EXP-INV-603_202612210023/metrics.json)
