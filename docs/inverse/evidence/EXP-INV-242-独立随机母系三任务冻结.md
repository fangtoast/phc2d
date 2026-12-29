---
title: EXP-INV-242 独立随机母系三任务冻结
summary: 16 个预留母系的 544 条推荐对应 245 个结构，三项任务分别有 7、6、5 组因重选带边改变选择。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-242
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 独立随机母系三任务冻结
dataset_scope: 215 后 16 个随机母系，B3–B4 TE
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-242_202612192138
---

# 独立随机母系三任务冻结

按 [237](EXP-INV-237-交换组合几何隔离.md) 隔离的 16 个母系已全部生成三任务推荐。相同候选与场响应下，固定原带边和逐点重选在扩隙、调频、覆盖中分别有 9、10、11 组选择一致。其余组可检验改选的实际价值，效益待 [243](../../../experiments/research/EXP-INV-243-独立三任务全区验证.md) 判定。

共生成 4694 个母系内去重的候选，544 条推荐和原样记录按掩膜合并成 245 个结构。1482 个单侧编辑已核验四点谱，可用于等预算的组合选址对照。多步覆盖与组合选址仍待执行。M9 运行 149 秒，共 0.662 核时。

[方案](../../../experiments/research/EXP-INV-242-独立随机母系三任务冻结.md) · [推荐](../../../runs/20261219/EXP-INV-242_202612192138/choice_map.csv) · [统计](../../../runs/20261219/EXP-INV-242_202612192138/metrics.json) · [核验](../../../runs/20261219/EXP-INV-242_202612192138/verification.log)
