---
title: EXP-INV-794 调频与开隙风险回放
summary: 预测带宽过小时回退到扩隙方案，两法开隙均达 249，但调频达标各少 2 和 4 个。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-794
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 调频与开隙风险回放
dataset_scope: 750 揭晓后的回放，阈值来自 384 个旧起点，沿用两个目标。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-794_202612211138
---

# 调频与开隙风险回放

原场能与校准的回退阈值分别为 0.005974 和 0.003796，实际改选 61 和 54 次。原调频推荐开隙判定不同的 12、330、341、371 四个起点均改为开隙。回退后两法调频分别达标 49 和 60 个，原为 51 和 64 个。

校准方法自身在回退前后均开隙的 232 个起点上，平均中心绝对误差增加 0.000371。单一阈值有代价。后续应检查能否在保留足够带宽的候选中继续调频。此次回放不改变 750 的正式判定。

[逐例](../../../runs/20261221/EXP-INV-794_202612211138/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-794_202612211138/verified.sha256)

[方案](../../../experiments/research/EXP-INV-794-调频与开隙风险回放.md) · [统计](../../../runs/20261221/EXP-INV-794_202612211138/metrics.json)
