---
title: EXP-INV-814 扩展候选临界保护复验
summary: 三个分歧中单点检查均未改变推荐，未证明否决收益。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-814
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 扩展候选临界保护复验
dataset_scope: 四十九选一的 360 个起点，三个临界分歧。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-814_202612211301
---

# 扩展候选临界保护复验

方向、固定保护、较紧侧查询和另一侧查询都覆盖 134 个，均无原命中损失。两种单点查询与方向法得分一致。相对固定保护，较紧侧查询的未覆盖计零平均相对带宽增加 0.00307 个百分点，区间下界为零。160、207 的方向推荐上带边仅分别高出目标约 0.000147、0.000050，需要关注跨求解器差异。

[逐例](../../../runs/20261221/EXP-INV-814_202612211301/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-814_202612211301/verified.sha256)

[方案](../../../experiments/research/EXP-INV-814-扩展候选临界保护复验.md) · [统计](../../../runs/20261221/EXP-INV-814_202612211301/metrics.json)
