---
title: EXP-INV-637 直边法向与切向响应
summary: 冻结方向模型在新起点降低单位置频移误差，直边法向效应随增减料变号。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-637
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 直边法向与切向响应
dataset_scope: 633 全部 30168 个边界位置，三锚点同位置回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-637_202612210311
---

# 直边法向与切向响应

对数能量、几何、方向、交换方向输入四者逐起点平均频移绝对误差为 15.33、8.17、6.55、18.52，单位为归一化频率百万分之一。方向法比几何法误差少 1.61，配对 97.5% 区间 [1.45,1.77]。交换方向后误差增加 11.96，区间 [10.98,13.01]。这些误差不能替代开隙评价。

只看平直 3×3 窗口，按每处自身的总梯度能量乘频率作投影校正。以增料降频和减料升频为正，法向分量相对切向的回归系数差在 5191 个增料位置为 0.177，在 5128 个减料位置为 −0.257。只用两个第三带锚点仍分别为 0.154 和 −0.126。该关联可能受位置权重和不同模态影响。638 将改用同位置两次响应的直接差值复核。

[逐起点统计](../../../runs/20261221/EXP-INV-637_202612210311/blocks.npz) · [核验](../../../runs/20261221/EXP-INV-637_202612210311/verified.sha256)

[方案](../../../experiments/research/EXP-INV-637-直边法向与切向响应.md) · [统计](../../../runs/20261221/EXP-INV-637_202612210311/metrics.json)
