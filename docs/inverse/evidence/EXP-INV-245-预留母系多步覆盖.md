---
title: EXP-INV-245 预留母系多步覆盖
summary: 预留组四点 FEM 估计完整策略 24 步覆盖 15/16，简化策略覆盖 13/16，待全区确认。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-245
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 预留母系多步覆盖
dataset_scope: 242 的 16 个预留母系，完整与简化各 24 步
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-245_202612192147
---

# 预留母系多步覆盖

按四点 FEM 校准值，完整策略从 8 步的 12 组覆盖增至 24 步的 15 组，简化策略从 12 组增至 13 组。同为 24 步时，完整策略的平均覆盖得分为 0.14390，简化策略为 0.07651。未覆盖记零，覆盖时计相对带隙。

母系 36 和 40 仅完整策略覆盖，38 两种均未覆盖，三组目标均为 0.44。完整策略在 15 组的四点评分更高。两方法同时改变场差排序和交换动作，单凭此对照无法分离两者贡献。全部 64 个推荐交 [246](../../../experiments/research/EXP-INV-246-预留编辑与覆盖全区验证.md) 检验四点外的极值与数值误差。M9 用时 118 秒，共 0.262 核时。

[方案](../../../experiments/research/EXP-INV-245-预留母系多步覆盖.md) · [推荐](../../../runs/20261219/EXP-INV-245_202612192147/choices.csv) · [核验](../../../runs/20261219/EXP-INV-245_202612192147/verification.log)
