---
title: EXP-INV-563 避开接触与学习修正的独立比较
summary: 学习选址在固定波矢超过避开相邻及类别平均规则，仍有 18 次选中相邻交换。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-563
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 避开接触与学习修正的独立比较
dataset_scope: 561 全部 76 个新起点，复用同一组候选和原样固定波矢
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-563_202612202134
---

# 避开接触与学习修正的独立比较

学习修正相对直接避开相邻组合有 18 次选择变化，平均多增宽 13.3，双侧 97.5% 区间为 [2.6,25.8]。相对训练类别均值有 25 次选择变化，平均多增宽 25.8，区间为 [11.1,42.7]。单位为归一化频率的百万分之一。

学习组和类别均值组分别有 18、23 次选中相邻交换。接触效应有方向性，但完全排除接触在固定点上损失了部分机会。564 检查极值重选后是否保留这一优势。

[逐例](../../../runs/20261220/EXP-INV-563_202612202134/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-563_202612202134/verified.sha256)

[方案](../../../experiments/research/EXP-INV-563-避开接触与学习修正的独立比较.md) · [统计](../../../runs/20261220/EXP-INV-563_202612202134/metrics.json)
