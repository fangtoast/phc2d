---
title: EXP-INV-546 关键位置的全区带宽效应
summary: 59410 八组交换方向一致，宽度变化均未超过保守误差，全区仍未开隙
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-546
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 关键位置的全区带宽效应
dataset_scope: 59410 两分支各四动作，交换前后共十六个终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-546_202612202025
---

# 关键位置的全区带宽效应

59410 的形状分支在交换后，四种后续动作的全区有符号带宽均减少 158–184 个百万分之一。交互分支反向交换后均增加 135–169 个百万分之一。两侧变化主要来自第三带峰，第四带谷的移动抵消了部分变化。

八对均通过单个终点的数值检查，但每对的保守误差之和为 1453–1886 个百万分之一，全部大于对应差值。交换前后所有宽度均为负。545 的固定点模态投影变化仍不足以证明这对位置可以可靠调节全区带宽。下一步用多步设计跟踪离开原测点的峰，并对全部终点做全区复核。

[配对](../../../runs/20261220/EXP-INV-546_202612202025/pairs.csv) · [合并统计](../../../runs/20261220/EXP-INV-546_202612202025/paired.json) · [核验](../../../runs/20261220/EXP-INV-546_202612202025/comparison.sha256)

[方案](../../../experiments/research/EXP-INV-546-关键位置的全区带宽效应.md) · [统计](../../../runs/20261220/EXP-INV-546_202612202025/metrics.json)
