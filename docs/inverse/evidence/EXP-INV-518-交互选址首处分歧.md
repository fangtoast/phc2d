---
title: EXP-INV-518 交互选址首处分歧
summary: 两批首处分歧中，对角去料最常改变选择，共边去料主导的假设未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-518
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 交互选址首处分歧
dataset_scope: 494 和 511 两种策略首次选择不同八格集合的 52 和 83 个起点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-518_202612201810
---

# 交互选址首处分歧

第一批 67 例有 52 例出现分歧，第二批 99 例有 83 例。固定分歧前的晶胞与场，仅打开对角去料交互即可复现完整选择的分别为 20 和 33 例，去掉该项改变完整选择的分别为 27 和 43 例。共边去料对应 18 和 20 例、22 和 28 例。对角去料四项计数均最高，共边去料主导的判据未通过。

80573 第一步由对角去料单独复现，59410 第二步由共边去料复现，78995 第二步由对角增料复现。20788 第二步没有任一项单独复现，去掉对角增料或对角去料均改变选择。各项可能重叠。这只定位选址变化。下一步需在保持其他参数不变时复核去掉分项后的物理收益。

[逐例位置](../../../runs/20261220/EXP-INV-518_202612201810/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-518_202612201810/verified.sha256)

[方案](../../../experiments/research/EXP-INV-518-交互选址首处分歧.md) · [统计](../../../runs/20261220/EXP-INV-518_202612201810/metrics.json)
