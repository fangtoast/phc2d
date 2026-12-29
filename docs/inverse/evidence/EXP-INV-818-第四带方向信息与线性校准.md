---
title: EXP-INV-818 第四带方向信息与线性校准
summary: 总量预测经线性校准后，方向法仍在两种增介质第四带对照上降低错序损失。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-818
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 第四带方向信息与线性校准
dataset_scope: 用 336 批拟合校准，在已揭盲 360 批对照。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-818_202612211332
---

# 第四带方向信息与线性校准

等接触时，原总量、常量、偏置校正、线性校准、方向法的错序损失依次为 70.05、57.97、60.72、62.37、0.69，单位为归一化频率百万分之一。线性校准减方向法的区间为 [46.06,79.43]。方向法在 239 个正差和 121 个负差中的准确率分别为 98.33% 和 93.39%。

等界面时线性校准和方向法损失为 15.92 和 5.13，差的区间为 [5.70,16.94]。简单仿射校准未解释优势。该子组在查看 811 后选取，后续需在不同位置和未见起点上前瞻检验。

[逐例](../../../runs/20261221/EXP-INV-818_202612211332/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-818_202612211332/verified.sha256)

[方案](../../../experiments/research/EXP-INV-818-第四带方向信息与线性校准.md) · [统计](../../../runs/20261221/EXP-INV-818_202612211332/metrics.json)
