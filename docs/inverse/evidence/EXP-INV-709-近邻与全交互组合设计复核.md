---
title: EXP-INV-709 近邻与全交互组合设计复核
summary: 近邻交互和全部交互均改善有限元平均带宽，开隙集合不变。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-709
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 近邻与全交互组合设计复核
dataset_scope: 120 个已见起点，192 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-709_202612210710
---

# 近邻与全交互组合设计复核

近邻交互相对线性法 45 胜 2 负，平均带宽增加 55.62 个归一化频率百万分之一，97.5% 区间 [31.93,85.77]。全部交互为 52 胜 6 负，增加 55.49，区间 [29.96,86.94]。近邻减全部的区间 [−5.93,7.74]，不能据此判定等效。三法均有 44 个正宽。近邻只使用 702 中 264/2514 对交互，实际生成标签已计算全量。由 722 核对 MPB。

[逐例](../../../runs/20261221/EXP-INV-709_202612210710/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-709_202612210710/verified.sha256)

[方案](../../../experiments/research/EXP-INV-709-近邻与全交互组合设计复核.md) · [统计](../../../runs/20261221/EXP-INV-709_202612210710/metrics.json)
