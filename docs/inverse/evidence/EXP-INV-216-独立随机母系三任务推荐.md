---
title: EXP-INV-216 独立随机母系三任务推荐
summary: 32 组新随机母系冻结 1088 条推荐，530 个不同结构待全区复核。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-216
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 独立随机母系三任务推荐
dataset_scope: 215 前 32 个随机母系，B3–B4 TE，目标 0.44 与 0.49
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-216_202612191805
---

# 独立随机母系三任务推荐

**新母系的推荐已冻结。** 原样与九种策略各在三个任务推荐一次，中心调频另有四种八步方案。1088 条记录共 530 个不同掩膜，几何和选择复核通过。32 个母系中只有 31 个在 FEM 128 四点仍开隙，全部保留。

相比固定点，允许带边重选在最大带隙、调频、覆盖三个任务分别改变 21、12、17 次选择。使用固定减量校准后，冻结场有 9 组改选，全更新有 11 组改选。每种迭代方法另需八步四点 FEM 反馈，校准和未校准共用轨迹。是否选得更好由[全区 MPB](../../../experiments/research/EXP-INV-217-随机母系全区带隙验证.md)判定。

[方案](../../../experiments/research/EXP-INV-216-独立随机母系三任务推荐.md) · [推荐](../../../runs/20261219/EXP-INV-216_202612191805/choice_map.csv) · [汇总](../../../runs/20261219/EXP-INV-216_202612191805/metrics.json) · [核验](../../../runs/20261219/EXP-INV-216_202612191805/verification.log)
