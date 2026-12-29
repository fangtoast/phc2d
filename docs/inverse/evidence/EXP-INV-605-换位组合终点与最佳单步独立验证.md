---
title: EXP-INV-605 换位组合终点与最佳单步独立验证
summary: 原 MPB 协议仅单步 41 判正，611 补入内部峰后该判定不稳，联合四步未确认优于单步。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-605
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 换位组合终点与最佳单步独立验证
dataset_scope: 269260 原样 17、单步 41、X 八步、联合四步
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-605_202612210025
---

# 换位组合终点与最佳单步独立验证

原协议四项均通过数值检查。按同一顺序，宽度为 −20、497、−349、171，阈值为 645、265、489、357，单位为归一化频率百万分之一。只有单步 41 通过原协议的正宽判据。联合四步未达到相对单步的优势判据。

单步 41 的原采样误差为零，但选中了 X。[611 共同位置复算](EXP-INV-611-双求解器竞争区域共同测量.md)在相同分辨率下找到更高的内部峰，宽度降至 158，低于原阈值。因此不能仅据原判定确认开隙。此处不将原误差阈值解释成连续域的严格误差界。

[逐例](../../../runs/20261221/EXP-INV-605_202612210025/design.csv) · [核验](../../../runs/20261221/EXP-INV-605_202612210025/design.sha256)

[方案](../../../experiments/research/EXP-INV-605-换位组合终点与最佳单步独立验证.md) · [统计](../../../runs/20261221/EXP-INV-605_202612210025/metrics.json)
