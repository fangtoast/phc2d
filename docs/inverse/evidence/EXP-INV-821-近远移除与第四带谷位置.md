---
title: EXP-INV-821 近远移除与第四带谷位置
summary: 125 号的近远移除都保留 M 点谷，方向模型判断对了频移顺序。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-821
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 近远移除与第四带谷位置
dataset_scope: 810 中原七项以外两种等接触移除方案均有实算的 43 对，来自 42 个起点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-821_202612211353
---

# 近远移除与第四带谷位置

125 号近点方案沿共边两点连线的梯度能量占比为 99.58%。原样、近点和远点的第四带谷均在 M，最低频率依次为 0.487205、0.490641 和 0.489501。近点减远点的实算差为 +0.001140，总量法预测 −0.000367，方向法预测 +0.000745。该案例的覆盖改变来自同一波矢的频率上升。

全部 43 对的原谷在两种修改后仍取到最低值。方向法和总量法分别判对 42、39 对。样本受推荐结果筛选，不能外推。822 在所有起点固定同一组候选位置，拆分单点响应与交互项。

[逐例](../../../runs/20261221/EXP-INV-821_202612211353/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-821_202612211353/verified.sha256)

[方案](../../../experiments/research/EXP-INV-821-近远移除与第四带谷位置.md) · [统计](../../../runs/20261221/EXP-INV-821_202612211353/metrics.json)
