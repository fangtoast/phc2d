---
title: EXP-INV-374 有限预算双终点复核
summary: 复核四分之一请求时，学习法选对 246 次，未稳定超过前两名差距规则。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-374
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 有限预算双终点复核
dataset_scope: 364 前 32 起点训练，三批 128 个起点开发回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-374_202612200729
---

# 有限预算双终点复核

## 哪些请求值得复核？

沿用 [373](EXP-INV-373-选址补算中点与终点.md) 排序，每批只允许四分之一请求补算前两名终点。学习法用两个候选的估计误差之和减去预测带宽差，优先处理得分高的请求。

| 分配规则 | 选中最优 / 256 | 平均带宽损失 × 10⁶ |
|---|---:|---:|
| 等概率期望 | 232.75 | 32.61 |
| 预测极差最大 | 237 | 22.70 |
| 前两名差距最小 | 244 | 17.98 |
| 学习分配 | 246 | 7.70 |

学习分配与最小差距规则在 64 个名额中重合 43 个。相对后者损失差为 −10.28，98.33% 配对区间为 [−31.23, 2.50]，单位同表。相对其余两个对照的区间均低于零，仍未通过三项判据。保留系数和尺度，换 [375](../../../experiments/research/EXP-INV-375-保留起点补算分配.md) 的保留起点复验。

WSL 单线程回放，已校验冻结选择、预算和未复核请求。区间条件于固定分配。

[方案](../../../experiments/research/EXP-INV-374-有限预算双终点复核.md) · [分配](../../../runs/20261220/EXP-INV-374_202612200729/locked.json) · [统计](../../../runs/20261220/EXP-INV-374_202612200729/metrics.json) · [核验](../../../runs/20261220/EXP-INV-374_202612200729/verified.sha256)
