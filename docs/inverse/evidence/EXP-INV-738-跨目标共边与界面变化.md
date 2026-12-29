---
title: EXP-INV-738 跨目标共边与界面变化
summary: 跨目标回放中分开计入内部共边和原界面接触优于只用界面变化。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-738
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨目标共边与界面变化
dataset_scope: 0.44 和 0.49 双向迁移，每折用另一目标中不同噪声组的 189 个起点拟合。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-738_202612210822
---

# 跨目标共边与界面变化

从 0.49 迁移至 0.44 时，按方向和带号分别拟合的界面变化模型、两类接触模型的中心频移误差为 117.31 和 93.48。反向迁移为 143.44 和 115.29。两次改善区间为 [19.16,28.46] 与 [22.07,34.44]，单位为归一化频率的百万分之一。

共享两条斜率并保留四个截距时，对应误差为 96.35 和 117.07，均优于原几何表。两向全部折次的内部共边斜率为负，原异相接触斜率为正。分开拟合斜率只在预测 0.44 时确认额外改善。频率仅有两个，739 在同晶胞内检查相同界面变化的配对。

[逐例](../../../runs/20261221/EXP-INV-738_202612210822/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-738_202612210822/verified.sha256)

[方案](../../../experiments/research/EXP-INV-738-跨目标共边与界面变化.md) · [统计](../../../runs/20261221/EXP-INV-738_202612210822/metrics.json)
