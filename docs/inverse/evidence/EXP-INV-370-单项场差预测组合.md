---
title: EXP-INV-370 单项场差预测组合
summary: 起点导数修正降低部分带宽损失，单一拟合系数未稳定超过未经标定的导数。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-370
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 单项场差预测组合
dataset_scope: 364 后 32 个、365 全部 64 个及 367 全部 32 个起点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-370_202612200718
---

# 单项场差预测组合

## 单处求解的场能否用于组合选址？

用 [369](EXP-INV-369-组合频移与局部场重分布.md) 两条路径的起点导数差修正单项频移相加。364 前 32 个起点拟合的统一乘数为 0.5874。各方法用相同的原样和十个单项物理谱。下表为四点带宽八选一的平均损失，单位为归一化频率的百万分之一。

| 检验批次 | 单项相加 | 原场方向修正 | 未标定导数差 | 拟合导数差 |
|---|---:|---:|---:|---:|
| 364 后半 | 426.78 | 123.91 | 66.07 | 84.43 |
| 365 | 278.58 | 67.15 | 85.18 | 93.82 |
| 367 | 236.56 | 148.80 | 78.63 | 120.49 |

拟合修正相对直接相加仅前两批校正区间排除零，相对原场方向模型三批均跨零。未通过稳定改善判据。统一乘数三批损失均高于未经标定的导数差。下一步对调两处减料，检验对称修正。所有结果均为已分析数据的回放。

WSL 复核原始频率、场张量来源、掩膜及旧损失，367 起点导数与路径求解相符。没有新增求解。

[方案](../../../experiments/research/EXP-INV-370-单项场差预测组合.md) · [统计](../../../runs/20261220/EXP-INV-370_202612200718/metrics.json) · [选择](../../../runs/20261220/EXP-INV-370_202612200718/choices.csv) · [核验](../../../runs/20261220/EXP-INV-370_202612200718/verified.sha256)
