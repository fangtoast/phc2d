---
title: EXP-INV-371 双向单项场修正
summary: 交换两个区域后取平均，三批四点带宽损失均低于单向 A，未稳定超过两个对照。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-371
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双向单项场修正
dataset_scope: 364 后 32 个起点、365 全部 64 个和 367 全部 32 个起点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-371_202612200719
---

# 双向单项场修正

## 两个修改区谁先谁后？

真实组合频移与顺序无关。[370](EXP-INV-370-单项场差预测组合.md) 用先减 A 后 B 的起点导数差，交换顺序可以得到第二个估计。下表比较两个顺序及两者算术平均。各方法只使用原样和十个单项的频谱与场。

| 批次 | 原场方向 | 先 A | 先 B | 双向平均 | 双向选中最优 |
|---|---:|---:|---:|---:|---:|
| 364 后半 | 123.91 | 66.07 | 58.32 | 16.43 | 61/64 |
| 365 | 67.15 | 85.18 | 46.54 | 63.10 | 109/128 |
| 367 | 148.80 | 78.63 | 53.60 | 28.34 | 56/64 |

损失为四点带宽八选一相对最优的差，单位为归一化频率的百万分之一。双向法相对先 A 与原场方向的六项比较，仅 364 后半相对原场方向的校正区间严格低于零。365 上反向单用的损失更低。不能据此断言对称修正始终更好。

在 367 上，双向法与原场方向均选对 56 次，选错时的损失不同。[372](../../../experiments/research/EXP-INV-372-双向修正全区补算.md) 补算与 368 不重叠的 19 个终点，保留所有原选择。

M9 作业 8839463 使用 64 核 74 秒补算 1280 个 B 的四点场。WSL 已校验结构、频率和三组旧损失。起点均已用于先前分析。

[方案](../../../experiments/research/EXP-INV-371-双向单项场修正.md) · [统计](../../../runs/20261220/EXP-INV-371_202612200719/metrics.json) · [选择](../../../runs/20261220/EXP-INV-371_202612200719/choices.csv) · [核验](../../../runs/20261220/EXP-INV-371_202612200719/verified.sha256)
