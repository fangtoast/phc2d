---
title: EXP-INV-820 覆盖增益的单组影响
summary: 125 号占相对总量法覆盖得分净增量的 88.9%，删去所在组后平均差仍为正。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-820
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 覆盖增益的单组影响
dataset_scope: 810 已揭盲的 360 例，逐一排除 60 个噪声组。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-820_202612211347
---

# 覆盖增益的单组影响

125 号目标为 0.49。两种方案均移除四处介质，保留三个共同修改位置。以零起始行列计，方向法将第四处从 (20,54) 换到 (55,52)，紧邻 (56,52)。有限元第四带最低频率从 0.489501 到 0.490641，跨过目标。两者第三带峰均低于目标。这是移除介质的个例，与 818 增介质子组分开解释。

删除 125 所在组后，方向法对总量法的平均覆盖得分差从 0.02398 降到 0.00271 个百分点，描述性区间为 [0.00047,0.00606] 个百分点。对共享系数，125 占净增量 85.6%。逐组删除后两项平均差均保持正值。不能将单例的大幅收益推广到所有起点，需用 815 检查目标附近的带边。

[逐例](../../../runs/20261221/EXP-INV-820_202612211347/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-820_202612211347/verified.sha256)

[方案](../../../experiments/research/EXP-INV-820-覆盖增益的单组影响.md) · [统计](../../../runs/20261221/EXP-INV-820_202612211347/metrics.json)
