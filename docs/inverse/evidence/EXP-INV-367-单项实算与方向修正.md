---
title: EXP-INV-367 单项实算与方向修正
summary: 新起点的方向模型仍能区分增强和抵消，带宽选址损失差的区间跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-367
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 单项实算与方向修正
dataset_scope: 366 前 32 个起点，64 次八选一
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-367_202612200703
---

# 单项实算与方向修正

## 方向修正能否选到更宽的带隙？

[366](EXP-INV-366-方向规律新起点.md) 的新起点上，每个起点实算原样和十个单项，比较以下三种组合预测。十六个组合的四点谱只用于评价。

| 方法 | 选中最优 / 64 | 平均带宽损失 × 10⁶ |
|---|---:|---:|
| 直接相加 | 53 | 236.56 |
| 距离修正 | 52 | 250.29 |
| 方向修正 | 56 | 148.80 |

方向法相对前两项的损失差分别为 −87.76 和 −101.49，按起点配对的 97.5% 区间分别为 [−349.92, 154.02] 和 [−363.33, 139.60]，单位同表。两个区间均跨零，未通过预设选址判据。三种方法只选出 72 个不同终点，下一步[全区复核](../../../experiments/research/EXP-INV-368-方向修正全区复核.md)比较实际带宽和保留原样的结果。

## 哪部分可以复现？

M 点第四带的 256 个近端组合中，沿连线的梯度分量占优时，132 组有 110 组增强。垂直分量占优时，124 组有 89 组抵消。直接按方向判断正确 199 组，冻结模型正确 201 组，正确率差的 95% 配对区间为 −1.56 至 3.13 个百分点。模型的组合项平均绝对误差为 0.000527，低于零预测的 0.000871 和距离模型的 0.000899。方向信息的作用得到复现，学习权重对简单方向规则的额外优势仍不确定。

M9 作业 8839353 使用 32 核 77 秒完成 864 次四点 FEM，WSL 复核输入和系数、掩膜、频谱、场张量与选择统计。

[方案](../../../experiments/research/EXP-INV-367-单项实算与方向修正.md) · [统计](../../../runs/20261220/EXP-INV-367_202612200703/metrics.json) · [方向](../../../runs/20261220/EXP-INV-367_202612200703/axis.json) · [选择](../../../runs/20261220/EXP-INV-367_202612200703/choices.csv) · [核验](../../../runs/20261220/EXP-INV-367_202612200703/verified.sha256)
