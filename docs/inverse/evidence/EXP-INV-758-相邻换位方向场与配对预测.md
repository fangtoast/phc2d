---
title: EXP-INV-758 相邻换位方向场与配对预测
summary: 方向场改善两个方向的第四带预测，频宽预测仅移除方向通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-758
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 相邻换位方向场与配对预测
dataset_scope: 757 全部 136 组，留一起点拟合，复用 676 原始场。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-758_202612210927
---

# 相邻换位方向场与配对预测

加入沿相邻连线与垂直方向的磁场梯度能量差后，第四带配对差平均绝对误差在新增组从 30.96 降至 9.78，移除组从 42.67 降至 15.39。两组误差降幅的 98.75% 区间分别为 [10.26,36.98] 和 [14.22,44.32]。频率误差放大一百万倍。

频宽误差在移除组从 55.81 降至 34.07，新增组从 56.87 到 56.13，后者降幅区间跨零。下一步分别预测上下带边，再取差值。以上只检验开发样本上的固定留出预测。

[逐例](../../../runs/20261221/EXP-INV-758_202612210927/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-758_202612210927/verified.sha256)

[方案](../../../experiments/research/EXP-INV-758-相邻换位方向场与配对预测.md) · [统计](../../../runs/20261221/EXP-INV-758_202612210927/metrics.json)
