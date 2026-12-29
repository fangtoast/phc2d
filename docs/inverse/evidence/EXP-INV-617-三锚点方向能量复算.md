---
title: EXP-INV-617 三锚点方向能量复算
summary: 222 个锚点的频率与 614 一致，逐方向能量合计的最大归一化偏差小于 2.11×10⁻¹³。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-617
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 三锚点方向能量复算
dataset_scope: 614 的 74 个起点，192 FEM 两个方向的局部能量
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-617_202612210137
---

# 三锚点方向能量复算

每个起点计算第三带首峰、第四带谷底与第三带竞争点。复算频率与 614 未翻转频率逐点相同。将两个梯度方向的能量分别保留，供 618 在相同输入下比较方向系数和总量系数。这里没有验证修改后的结构。

[逐点误差](../../../runs/20261221/EXP-INV-617_202612210137/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-617_202612210137/verified.sha256)

[方案](../../../experiments/research/EXP-INV-617-三锚点方向能量复算.md) · [统计](../../../runs/20261221/EXP-INV-617_202612210137/metrics.json)
