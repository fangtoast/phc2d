---
title: EXP-INV-258 轴向补点对照
summary: 同为 44 点，轴向组减少上带边超限，对角线组减少下带边超限。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-258
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 轴向补点对照
dataset_scope: 217 的 530 个开发终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-258_202612192228
---

# 轴向补点对照

511 个可判结构中，轴向组将原四轮追踪的 13 个新增超限全部消除，未引入新超限。对角线组仍漏掉这 13 个，但下带边和目标裕量超限更少。单个结构可能同时有两侧超限。

| 方案 | 任一带边超限 | 母系等权超限率 | 下带边超限 | 上带边超限 | 裕量超限 | 虚假开隙 |
|---|---:|---:|---:|---:|---:|---:|
| 均匀 | 78 | 16.77% | 62 | 29 | 62 | 11 |
| 原四轮 | 73 | 15.70% | 43 | 40 | 43 | 8 |
| 轴向 | 60 | 12.92% | 43 | 27 | 43 | 8 |
| 对角线 | 66 | 14.40% | 35 | 41 | 35 | 5 |

相对对角线组，轴向消除 14 个超限，新增 8 个。轴向组平均宽度高估较低，但平均裕量高估为 0.000193，高于对角线的 0.000105。四组均无虚假目标覆盖。轴向点针对已知失败设计，且两组测点到 Γ 的距离不同。该对照支持检查方向互补性，是否迁移见[独立验证方案](../../../experiments/research/EXP-INV-259-独立轴向补点验证.md)。

[方案](../../../experiments/research/EXP-INV-258-轴向补点对照.md) · [逐例](../../../runs/20261219/EXP-INV-258_202612192228/cases.csv) · [分组比较](../../../runs/20261219/EXP-INV-258_202612192228/comparison.json) · [核验](../../../runs/20261219/EXP-INV-258_202612192228/verification.log)
