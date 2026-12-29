---
title: EXP-INV-253 自动选点引导修复
summary: 四组自动选点在母系 23 上选出四个不同结构，六点估计裕量均为正，待全区复核。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-253
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 自动选点引导修复
dataset_scope: 227 的母系 23 完整法终点，251 的 44 点回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-253_202612192209
---

# 自动选点引导修复

在目标频率 0.49 下，四种选点规则分别提供四个锚点与两个补充点。每组都执行九次编辑，并按同一六点评分选出一个非初态结构。四个推荐的掩膜均不同。

| 选点规则 | 推荐步数 | 六点 FEM 估计裕量 |
|---|---:|---:|
| 均匀 | 6 | 0.000238 |
| 单轮 | 6 | 0.000026 |
| 两轮分别追踪两侧 | 9 | 0.001538 |
| 四轮追踪限制侧 | 9 | 0.000345 |

每组使用已有 MPB 频谱的 44 点回放及 60 个 FEM 查询。均匀与单轮组在初筛中误判原结构已覆盖，这里强制继续修复，用于分开评价触发判断和修改效果。四组稀疏估计均为正，须经[255 全区复核](../../../experiments/research/EXP-INV-255-自动修复全区复核.md)才能判断是否修复。

[方案](../../../experiments/research/EXP-INV-253-自动选点引导修复.md) · [推荐](../../../runs/20261219/EXP-INV-253_202612192209/choices.csv) · [选点索引](../../../runs/20261219/EXP-INV-253_202612192209/picks.json) · [核验](../../../runs/20261219/EXP-INV-253_202612192209/verification.log)
