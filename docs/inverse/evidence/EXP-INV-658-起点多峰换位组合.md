---
title: EXP-INV-658 起点多峰换位组合
summary: 87 组中多峰子集与全换位有 14 组不同，已锁定五组候选。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-658
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 起点多峰换位组合
dataset_scope: 87 个已见起点，192 FEM 单对换位响应，未评价组合终点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-658_202612210455
---

# 起点多峰换位组合

用 606 对换位的 7272 个波矢求解推算组合响应。87 组中，多峰子集与全部换位、最优顺序前缀、只看高对称点的子集分别有 14、12、41 组选择不同。允许保留原样，多峰子集没有选空集。五种方法共 435 个候选，去重后有 234 个掩膜。

这些差异只说明选法不同。单次换位的响应相加可能遗漏换位之间的相互作用和新出现的带边。由 659 统一搜索终点极值，比较实际带宽和开隙数。

[逐组选择](../../../runs/20261221/EXP-INV-658_202612210455/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-658_202612210455/verified.sha256)

[方案](../../../experiments/research/EXP-INV-658-起点多峰换位组合.md) · [统计](../../../runs/20261221/EXP-INV-658_202612210455/metrics.json)
