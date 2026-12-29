---
title: EXP-INV-777 原样求解偏差的调频迁移
summary: 在两种调频选址的全部 372 个共同有效起点上，MPB 中心均低于有限元，原样偏差可部分预测编辑后偏差。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-777
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 原样求解偏差的调频迁移
dataset_scope: 正方晶格 B3–B4 TE，已见结构与两种数值配置的探索性比较。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-777_202612211033
---

# 原样求解偏差的调频迁移

两种方法在 372 个起点上均修改了结构。以归一化频率百万分之一计，直接使用有限元、用其他组原样均值校正、用本晶胞原样校正的中心平均绝对误差，多峰谷法为 321.91、69.00、49.82，几何校准法为 320.72、67.75、48.59。

本晶胞校正相对均值的误差降幅 98.75% 区间分别为 [8.39,29.98]、[8.12,29.91]。结果包含网格、离散方式及求解器差异。778 检查是否影响调频方案选择。

[逐例](../../../runs/20261221/EXP-INV-777_202612211033/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-777_202612211033/verified.sha256)

[方案](../../../experiments/research/EXP-INV-777-原样求解偏差的调频迁移.md) · [统计](../../../runs/20261221/EXP-INV-777_202612211033/metrics.json)
