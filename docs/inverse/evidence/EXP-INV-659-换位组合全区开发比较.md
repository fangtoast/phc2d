---
title: EXP-INV-659 换位组合全区开发比较
summary: 多峰子集相对全换位 11 胜 3 负，正宽由 34 增至 35，相对顺序前缀 9 胜 3 负。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-659
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 换位组合全区开发比较
dataset_scope: 87 个已见开发起点，五臂锁定后 192 FEM 全区网格及局部追踪。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-659_202612210457
---

# 换位组合全区开发比较

自由子集通过本轮开发目标。相对全换位多出的一例正宽来自 311359，原样已有正宽，全换位后闭合，子集保住并拓宽了带隙。其余 73 个与全换位相同的方案也计入均值。

| 对照 | 子集胜 / 负 | 平均带宽差及描述性 95% 区间（百万分之一） | 对照正宽 / 退步 |
|---|---:|---:|---:|
| 原样 | 85 / 2 | +785.39 [695.11, 875.38] | 31 / 0 |
| 全换位 | 11 / 3 | +62.02 [12.85, 123.92] | 34 / 6 |
| 顺序前缀 | 9 / 3 | +13.90 [3.14, 27.34] | 35 / 3 |
| 四点子集 | 38 / 3 | +209.48 [140.40, 285.82] | 35 / 2 |

自由子集正宽 35 组，402834 和 441348 仍低于原样。前者与顺序前缀相同，后者只选一对换位。下一步在固定波矢拆分叠加误差与漏峰漏谷，并复核跨求解器方向。样本已用于开发，不能据此声称独立泛化或等预算优势。M9 分配 69.32 核时。

[逐组结果](../../../runs/20261221/EXP-INV-659_202612210457/contrast.csv) · [作业统计](../../../runs/20261221/EXP-INV-659_202612210457/sacct.txt) · [核验](../../../runs/20261221/EXP-INV-659_202612210457/verified.sha256)

[方案](../../../experiments/research/EXP-INV-659-换位组合全区开发比较.md) · [统计](../../../runs/20261221/EXP-INV-659_202612210457/metrics.json)
