---
title: EXP-INV-823 移除选址与单阈值对照
summary: 325 个起点上方向法的错序损失为 1.13，低于总量法的 5.96 和单阈值的 26.06。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-823
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 移除选址与单阈值对照
dataset_scope: 第四组移除位置，60 个噪声组，原第四带谷固定波矢。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-823_202612211400
---

# 移除选址与单阈值对照

在 810 未计算两种候选的 325 个起点上，固定近点、固定远点、总量法、单阈值和方向法的平均错序损失分别为 83.89、24.20、5.96、26.06 和 1.13，单位为归一化频率的百万分之一。方向法四项比较均通过，相对总量法降幅的 98.75% 区间为 [1.19, 9.91]。两法含平局半分的准确率为 94.31% 和 90.00%。

只用平行方向的能量占比设阈值不足以重现效果。此处使用已知起点的新位置，仍需检验其他波矢处的竞争。

[逐例](../../../runs/20261221/EXP-INV-823_202612211400/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-823_202612211400/verified.sha256)

[方案](../../../experiments/research/EXP-INV-823-移除选址与单阈值对照.md) · [统计](../../../runs/20261221/EXP-INV-823_202612211400/metrics.json)
