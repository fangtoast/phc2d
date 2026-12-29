---
title: EXP-INV-812 临界候选单点检出
summary: 较紧一侧查到两个失效，但检出率差区间触零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-812
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 临界候选单点检出
dataset_scope: 十个噪声组共 25 个预测临界候选，包含未推荐项。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-812_202612211259
---

# 临界候选单点检出

较紧侧与另一侧分别检出 2 和 0 个失效，差占全体候选 8 个百分点，95% 区间为 [0,18.75] 个百分点。原命中和原未命中各有一个失效。五个被推荐候选都未失效，不能由检出结果推断设计改善。

[逐例](../../../runs/20261221/EXP-INV-812_202612211259/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-812_202612211259/verified.sha256)

[方案](../../../experiments/research/EXP-INV-812-临界候选单点检出.md) · [统计](../../../runs/20261221/EXP-INV-812_202612211259/metrics.json)
