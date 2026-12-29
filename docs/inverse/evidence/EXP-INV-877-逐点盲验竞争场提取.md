---
title: EXP-INV-877 逐点盲验竞争场提取
summary: 348 个原样的十处竞争场通过归一化及极值核对。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-877
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 逐点盲验竞争场提取
dataset_scope: 876 的全部起点，仅使用原样场。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-877_202612220801
---

# 逐点盲验竞争场提取

局部梯度能量归一化最大偏差约 2.12×10⁻¹³。以 0.0005 为阈值，第三带前两峰接近的有 10 个起点，第四带前两谷接近的为零。此处仅提取输入，实际编辑后的极值可能变化。

[逐例](../../../runs/20261222/EXP-INV-877_202612220801/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-877_202612220801/verified.sha256)

[方案](../../../experiments/research/EXP-INV-877-逐点盲验竞争场提取.md) · [统计](../../../runs/20261222/EXP-INV-877_202612220801/metrics.json)
