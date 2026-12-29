---
title: EXP-INV-514 交换估计的起始位置敏感性
summary: 按波矢推算改善 87801 前向选择，反向仍有七组起始行列超过遗憾门槛。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-514
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 交换估计的起始位置敏感性
dataset_scope: 6297 与 87801 两方向两档网格，逐一回放 49 种起始行列
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-514_202612201730
---

# 交换估计的起始位置敏感性

6297 的两种推算方法在所有起始行列下均达到遗憾不超过 0.00005，未见逐点估计的额外收益。87801 的 256 网格前向，逐点推算将 36 个未观测位置的平均绝对误差从 59.6 降到 17.6，选中实算最优由 28 次增至 42 次，平均遗憾从 14.5 降到 3.2，单位为归一化频率的百万分之一。

87801 反向两档网格均有 7/49 组未通过。失败均对应以 3968 为原去料位置的起始列，换行仍无法恢复，最大遗憾约 143。逐点推算也会误选。下一步检查该列对物理响应的非加性影响，并用独立起点检验。每张表只有一个结构背景，不能将行列当作独立重复。

[逐行列](../../../runs/20261220/EXP-INV-514_202612201730/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-514_202612201730/verified.sha256)

[方案](../../../experiments/research/EXP-INV-514-交换估计的起始位置敏感性.md) · [统计](../../../runs/20261220/EXP-INV-514_202612201730/metrics.json)
