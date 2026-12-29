---
title: EXP-INV-806 新组方向与临界查询冻结
summary: 原命中中方向法和保护法无分歧，七选一不能检验临界否决。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-806
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新组方向与临界查询冻结
dataset_scope: 60 组、360 个新噪声起点，七个选项。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-806_202612211244
---

# 新组方向与临界查询冻结

方向法与总量法在扩隙、调频、指定频率扩隙中分别改选 32、89、38 次。原样覆盖的 115 例中，90 例建议修改，预测余量最小约 0.001245，高于保护阈值 0.00050009。808 仍按原方案记录零触发。

另在 812 检查包括未被推荐方案在内的临界候选。该诊断不能替代 808 的设计验证。

[逐例](../../../runs/20261221/EXP-INV-806_202612211244/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-806_202612211244/verified.sha256)

[方案](../../../experiments/research/EXP-INV-806-新组方向与临界查询冻结.md) · [统计](../../../runs/20261221/EXP-INV-806_202612211244/metrics.json)
