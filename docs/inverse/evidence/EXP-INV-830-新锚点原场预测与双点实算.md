---
title: EXP-INV-830 新锚点原场预测与双点实算
summary: 新锚点上方向模型对两种匹配的原谷排序准确率为 93.89% 和 88.06%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-830
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新锚点原场预测与双点实算
dataset_scope: 819 的 360 个起点，冻结预测与 828 原第四带谷处的完整修改频率对照。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-830_202612211454
---

# 新锚点原场预测与双点实算

模型只用原样场和几何信息选择修改。等接触时总量、线性校准和方向法平均错序损失为 49.60、19.52 和 1.11。等界面时分别为 40.57、25.58 和 3.41。单位为归一化频率的百万分之一。方向法相对这两种方法以及固定近点、固定远点的八项比较均通过。

等接触最大失误在 256 号，方向法预测 +0.53，完整四点实算 −46.45，双点实算 −49.89。等界面最大失误在 232 号，三者为 +10.03、−113.46、−113.51。两例说明实算局部作用可能纠错，尚不能推断低分差补算的平均收益。831 固定补算比例，等待 819 全区结果。

[逐例](../../../runs/20261221/EXP-INV-830_202612211454/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-830_202612211454/verified.sha256)

[方案](../../../experiments/research/EXP-INV-830-新锚点原场预测与双点实算.md) · [统计](../../../runs/20261221/EXP-INV-830_202612211454/metrics.json)
