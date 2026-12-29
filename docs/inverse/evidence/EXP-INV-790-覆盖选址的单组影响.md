---
title: EXP-INV-790 覆盖选址的单组影响
summary: 6 次改选只获一条历史误差支持，其中 4 次对应开发晶胞 104。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-790
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 覆盖选址的单组影响
dataset_scope: 逐一排除 64 个开发组，对新组重选。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-790_202612211126
---

# 覆盖选址的单组影响

336 个起点中有 14 个至少在一次删除下改选，原 20 个风险改选中占 11 个。逐组删除后的多数票与完整选择全部相同。113、246、323、351 的相邻增加方案仅在 104 的残差下覆盖，第三带误差为 −0.002684。170 和 258 各由另一个样本支持。791 检查按预测频移尺度换算的影响。

[逐例](../../../runs/20261221/EXP-INV-790_202612211126/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-790_202612211126/verified.sha256)

[方案](../../../experiments/research/EXP-INV-790-覆盖选址的单组影响.md) · [统计](../../../runs/20261221/EXP-INV-790_202612211126/metrics.json)
