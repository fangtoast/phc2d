---
title: EXP-INV-606 两条换位路径的逐步全区检验
summary: 兼顾内部峰的四步组合在 192 FEM 全区重搜由负转正，宽度 0.000178，优于最佳单步。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-606
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 两条换位路径的逐步全区检验
dataset_scope: 269260 一个起点，两条路径共 12 个编辑终点，192 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-606_202612210029
---

# 两条换位路径的逐步全区检验

X 路八步的 M 谷减 X 峰从 0.000640 单调增至 0.001944，但全区有符号宽度由 −0.000070 降至 −0.000400。联合路四步的全区宽度依次约为 103、171、177、178，单位为归一化频率百万分之一。首步为 604 中的最佳单步。四步终点相对首步的提升主要出现在第二步，最后一步仅增加约 0.9 个同单位。

联合终点由逐点频移相加预测为 0.000214，38 点实算 0.000208，加入全区和内部细网格后为 0.000178。通过本例预设 FEM 判据。峰位约为 (−0.03493,0.10662)，谷位在 M。605 另用 MPB 复核，607 检查分辨率漂移，不能用本例替代泛化评价。

[逐步对照](../../../runs/20261221/EXP-INV-606_202612210029/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-606_202612210029/verified.sha256)

[方案](../../../experiments/research/EXP-INV-606-两条换位路径的逐步全区检验.md) · [统计](../../../runs/20261221/EXP-INV-606_202612210029/metrics.json)
