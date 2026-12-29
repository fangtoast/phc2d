---
title: EXP-INV-279 缺口保留与单带冻结
summary: 双带法 32 组全部采用编辑，单带法保留两组，两法有十组选择不同。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-279
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 缺口保留与单带冻结
dataset_scope: 277 同形移除缺口，四点预测
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-279_202612192339
---

# 缺口保留与单带冻结

[196 的逐例结果](../../../runs/20261219/EXP-INV-196_202612191605/cases.csv)中首选优于随机的 14 例里，65、67、71、78 四例仍比原样差。为区分相对随机的改善和实际设计收益，在 277 的 1556 个位置上加入原样基准与 B4 单带选址。

32 个起点上，双带首选预测有符号带宽均优于母体。允许保留与强制修改给出相同掩膜，因而该比较对可判样本必为零，不能验证保留策略有效。单带选址后用相同双带准则筛查，保留两组。两种选址在强制与允许保留时各有十组不同。全区结果仍待复核，需新增九个不同掩膜。

[方案](../../../experiments/research/EXP-INV-279-缺口保留与单带冻结.md) · [逐例](../../../runs/20261219/EXP-INV-279_202612192339/choices.csv) · [核验](../../../runs/20261219/EXP-INV-279_202612192339/verification.log)
