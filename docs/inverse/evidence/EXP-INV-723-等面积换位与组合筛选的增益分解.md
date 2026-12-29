---
title: EXP-INV-723 等面积换位与组合筛选的增益分解
summary: 五个新增保守开隙均来自等面积换位，组合筛选未再增加开隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-723
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 等面积换位与组合筛选的增益分解
dataset_scope: 120 个已见起点中，起点、全部换位、末轮组合共同有效 116 组。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-723_202612210746
---

# 等面积换位与组合筛选的增益分解

三臂在 MPB 下分别保守开隙 33、38、38 组。按换位、筛选、总变化分解，MPB 平均带宽分别增加 795.28、27.87、823.15 个归一化频率百万分之一。换位的 98.33% 区间为 [660.46,901.28]，有限元同向。筛选区间 [−19.06,134.65]，未复现有限元的小幅正收益。四组未决。

598133 是唯一换位明显退步且筛选明显恢复的样本。MPB 带宽从 0.005558 降为 0.002204 后回升到 0.006203。事后剔除此例，余下 115 组的筛选平均差为 −6.66 个百万分之一。保留全组结论，用 724 分解反例。

[逐例](../../../runs/20261221/EXP-INV-723_202612210746/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-723_202612210746/verified.sha256)

[方案](../../../experiments/research/EXP-INV-723-等面积换位与组合筛选的增益分解.md) · [统计](../../../runs/20261221/EXP-INV-723_202612210746/metrics.json)
