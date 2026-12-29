---
title: EXP-INV-269 实算带宽选址学习
summary: 权重 1.15 在 16 个评价母系中仅改变 46 的选择，训练留一没有新增收益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-269
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 实算带宽选址学习
dataset_scope: 266 同一候选，32 个训练母系和 16 个评价母系
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-269_202612192310
---

# 实算带宽选址学习

按选中结构的实算带宽学习，竞争权重为 1.15。训练留一中 31 折得到 1.15，留出 15 时为 1，所有留出母系的选择均与原权重 1 相同。16 个已见评价母系仅 46 改变选择，带宽从 0.017878 增至 0.026622，其余 15 组同选，未决为零。

平均带宽从 0.021391 增至 0.021938，平均相对带隙从 4.297% 增至 4.366%。增量来自单个母系，保留未校准对照。下一步在完整单向编辑池检验。

[方案](../../../experiments/research/EXP-INV-269-实算带宽选址学习.md) · [权重](../../../runs/20261219/EXP-INV-269_202612192310/weights.json) · [留一](../../../runs/20261219/EXP-INV-269_202612192310/loo.json) · [评价](../../../runs/20261219/EXP-INV-269_202612192310/metrics.json) · [核验](../../../runs/20261219/EXP-INV-269_202612192310/verification.log)
