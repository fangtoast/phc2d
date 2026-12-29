---
title: EXP-INV-389 双区减料的调频门槛
summary: 后批 53 个可判修改中，补原样峰位降低调频门槛误差，两个固定目标下的决定均未改变。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-389
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双区减料的调频门槛
dataset_scope: 377 后批 21 个完整起点，前批待回传
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-389_202612200825
---

# 双区减料的调频门槛

双区减料使 53 个修改的两条带边均上移。按起点先平均，四点估计调频门槛的绝对误差为 0.000695，加原样共同网格 B3 峰位后为 0.000255，配对差的 97.5% 区间为 [−0.001013, −0.000069]。53 个修改中有 18 个需要四点外补算。仅以粗网格选峰为 0.000555，同时用粗网格估计原样上带边为 0.000538。

在 0.44 和 0.49 两个目标上，四种方法相对全区的接受与拒绝均无误判。门槛精度的改善没有带来新的正确选择。起点 6 的两个修改未决，前批亦有未决，不能认定稳定迁移。

[逐项](../../../runs/20261220/EXP-INV-389_202612200825/holdout.csv) · [核验](../../../runs/20261220/EXP-INV-389_202612200825/holdout.sha256)

[方案](../../../experiments/research/EXP-INV-389-双区减料的调频门槛.md) · [统计](../../../runs/20261220/EXP-INV-389_202612200825/holdout.json)

前批 28 个完整起点、63 个动作，四点加原样峰位使平均门槛误差从 0.000825 降至 0.000281，配对差区间 [−0.001123, −0.000097]。两目标均未改变接受与拒绝，七个结构未决。两批均未满足无未决要求。[前批统计](../../../runs/20261220/EXP-INV-389_202612200825/front.json) · [核验](../../../runs/20261220/EXP-INV-389_202612200825/front.sha256)
