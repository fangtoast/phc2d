---
title: EXP-INV-816 扩容推荐与七选一实算上限
summary: 扩容推荐超过原七项的实算上限，新增开隙两例、调准两例、覆盖三例。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-816
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 扩容推荐与七选一实算上限
dataset_scope: 810 同批 360 个起点，三任务分别与原七项事后最好得分配对。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-816_202612211318
---

# 扩容推荐与七选一实算上限

相对原七项逐起点实算最好分数，方向法扩容后平均相对带宽提高 0.05386 个百分点，247 个两次推荐都开隙的起点上中心绝对误差降低 0.00010954，未覆盖计零的相对带宽提高 0.05437 个百分点。三项区间下界均为正，原来可达的达标机会无损失。

新增开隙为 165、179，调准为 252、359，覆盖为 104、125、330。新增覆盖均在 0.49，其中 104 和 330 同规模总量法也能做到。扩容的收益不能全部归于方向修正。

[逐例](../../../runs/20261221/EXP-INV-816_202612211318/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-816_202612211318/verified.sha256)

[方案](../../../experiments/research/EXP-INV-816-扩容推荐与七选一实算上限.md) · [统计](../../../runs/20261221/EXP-INV-816_202612211318/metrics.json)
