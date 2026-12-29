---
title: EXP-INV-831 小频差双点复算的全区检验
summary: 各补算 36 个小频差请求，等接触和等界面错序损失分别降低约 71% 和 45%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-831
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 小频差双点复算的全区检验
dataset_scope: 两种匹配各 360 个请求，原谷双点回放，全区第四带谷评价。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-831_202612211454
---

# 小频差双点复算的全区检验

每种匹配按冻结预测差选择 10%，各需 72 次单波矢求解。按不补算、随机补算期望、小频差补算、全补算的顺序，等接触平均损失为 1.107、0.996、0.319、0.002，等界面为 3.412、3.072、1.875、0.018。单位为归一化频率百万分之一。相对不补算和同量随机的四项比较均通过。

分别纠正 15 和 16 次，新增 1 和 0 次错序。规则受同组固定点结果启发，且全区最低点均未移走。尚不能推断独立泛化、实际加速或达标率改善。

[逐例](../../../runs/20261221/EXP-INV-831_202612211454/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-831_202612211454/verified.sha256)

[方案](../../../experiments/research/EXP-INV-831-小频差双点复算的全区检验.md) · [统计](../../../runs/20261221/EXP-INV-831_202612211454/metrics.json)
