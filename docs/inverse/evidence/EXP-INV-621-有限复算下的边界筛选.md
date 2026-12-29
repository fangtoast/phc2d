---
title: EXP-INV-621 有限复算下的边界筛选
summary: 每个起点预选 32 个位置再用实算单点响应配对，方向法通过三项叠加复评对照。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-621
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 有限复算下的边界筛选
dataset_scope: 74 起点，三种模型各选 2368 个翻转位置，历史响应回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-621_202612210210
---

# 有限复算下的边界筛选

每个模型保留 16 个撤回位置和 16 个换入位置，允许重新配对。全量逐位置翻转为 26,424 次，名单内为 2,368 次，占 8.96%。这里仅统计推断阶段的候选位置，不计模型训练、获取场、搜峰和最终整体验证。

归一化频率以百万分之一计。方向法相对比例、几何和自身不复算的平均宽度差分别为 17.52、9.88、79.06，配对 98.33% 区间为 [9.03,28.33]、[3.32,18.09]、[60.03,99.35]。相对自身不复算 70 胜 4 平。该比较基于同一套单点响应，重配对直接优化此指标，仍可能受叠加偏差和峰位转移影响。622 检验实际组合终点。

[逐组重配对](../../../runs/20261221/EXP-INV-621_202612210210/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-621_202612210210/verified.sha256)

[方案](../../../experiments/research/EXP-INV-621-有限复算下的边界筛选.md) · [统计](../../../runs/20261221/EXP-INV-621_202612210210/metrics.json)
