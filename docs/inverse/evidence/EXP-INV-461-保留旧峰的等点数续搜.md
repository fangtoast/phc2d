---
title: EXP-INV-461 保留旧峰的等点数续搜
summary: 保留旧峰改善 29967，整批正宽仍为 62，平均宽度优势未通过。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-461
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 保留旧峰的等点数续搜
dataset_scope: 452 的 78 个新起点，13 组改动查询，65 组复用同一更新法终点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-461_202612201442
---

# 保留旧峰的等点数续搜

在 13 个查询位置中留一个给旧峰中心，29967 的有符号宽度由 −0.005503 改善至 −0.002662。用普通偏移位置替代则仍为 −0.005503。三者在该例均未开隙。

相对直接更新和偏移对照，保留旧峰均为两组改善、两组退步，平均增加 0.000045，配对 97.5% 区间为 [−0.000012, 0.000149]。三者均有 62 个正宽，452 新增四例均未改变。保留旧峰可缓解特定反例，但当前证据不支持统一替换。

[逐例宽度](../../../runs/20261220/EXP-INV-461_202612201442/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-461_202612201442/verified.sha256)

[方案](../../../experiments/research/EXP-INV-461-保留旧峰的等点数续搜.md) · [统计](../../../runs/20261220/EXP-INV-461_202612201442/metrics.json)
