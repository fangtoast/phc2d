---
title: EXP-INV-838 四点与八点联合设计
summary: 联合选择比四点方向法多调准 15 个起点，余量保护未通过覆盖得分判据。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-838
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 四点与八点联合设计
dataset_scope: B3–B4 TE 两频率 60 组 360 起点，694 个新增掩膜的有限元回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-838_202612211710
---

# 四点与八点联合设计

保留原样并允许八点候选后，方向法开隙从 249 增至 250，调准从 30 增至 45，覆盖从 134 增至 136。各任务均未丢失四点方向法原有命中。调频在 248 个共同开隙起点上的平均中心绝对误差下降 0.000856，99.5% 配对区间为 [0.000765, 0.000938]。

总量法调准也从 29 增至 44。联合选择内方向法相对总量法的三项平均得分通过，达标数仅多 1、1、0。余量保护使覆盖从 136 增至 137，预留 0.0005 后从 128 增至 134，标称覆盖得分增量的区间跨零。十项比较中九项通过。不能把扩大候选带来的收益归给方向交互。

M9 用时合计 153.69 核时。下一步用 839 固定候选数量并逐例比较四点原型，用 840 复核求解器差异。

[逐例](../../../runs/20261221/EXP-INV-838_202612211710/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-838_202612211710/verified.sha256)

[方案](../../../experiments/research/EXP-INV-838-四点与八点联合设计.md) · [统计](../../../runs/20261221/EXP-INV-838_202612211710/metrics.json)
