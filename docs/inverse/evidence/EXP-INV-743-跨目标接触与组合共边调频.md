---
title: EXP-INV-743 跨目标接触与组合共边调频
summary: 共享系数相对原场能改善调频，加入组间共边后达标数最高，增益仍未通过对照。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-743
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 跨目标接触与组合共边调频
dataset_scope: B3–B4 TE 两个目标，384 个已见起点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-743_202612210832
---

# 跨目标接触与组合共边调频

按原场能、仅界面、共享系数、分组系数、共享加组间共边、局部几何表的顺序，开隙且中心误差不超过 0.001 的数量依次为 48、66、67、66、73、70。共享较原场能在共同开隙的 274 例中平均减少中心绝对误差 0.000150，区间为 0.000084 至 0.000222。六项比较仅此项通过。

加入组间共边比共享多达标 15 例、丢失 9 例，比局部表多 10 例、丢失 7 例。两项误差改善区间均跨零。需要继续检验共边相对于局部场的方向是否提供额外信息。

[逐例](../../../runs/20261221/EXP-INV-743_202612210832/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-743_202612210832/verified.sha256)

[方案](../../../experiments/research/EXP-INV-743-跨目标接触与组合共边调频.md) · [统计](../../../runs/20261221/EXP-INV-743_202612210832/metrics.json)
