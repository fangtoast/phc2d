---
title: EXP-INV-644 双网格补查竞争峰
summary: 双网格找回两例额外退步，但误弃一次有效改善。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-644
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 双网格补查竞争峰
dataset_scope: 634 已见的 87 个方向限额终点，64 FEM 选峰，192 FEM 复算。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-644_202612210342
---

# 双网格补查竞争峰

粗网格直接定位和在起点细网格上叠加粗网格频移得到相同的拒绝决定。两者及其并集都拦截 4/6 例退步，比 643 多拦截 350347 和 441348，漏掉 332145、402834。正宽数保持 35，平均带宽比 643 并集高 17.93 个归一化频率百万分之一。补点使一个终点的参考带宽降低超过 10⁻⁷，两套参考下的统计结论相同。

三种方案都误弃 336855，未通过零误弃判据。其起点 427 点带宽 0.001836，全区仅 0.000590。终点全区带宽 0.000798，超过原样，却被高估的起点挡住。648 将把终点补点同样用于起点。

该结果仅用于同组回放。两次内存超限尝试均未进入统计，逐次回收后完成计算。

[逐例](../../../runs/20261221/EXP-INV-644_202612210342/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-644_202612210342/verified.sha256)

[方案](../../../experiments/research/EXP-INV-644-双网格补查竞争峰.md) · [统计](../../../runs/20261221/EXP-INV-644_202612210342/metrics.json)
