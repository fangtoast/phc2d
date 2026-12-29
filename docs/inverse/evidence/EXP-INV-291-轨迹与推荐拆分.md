---
title: EXP-INV-291 轨迹与推荐拆分
summary: 固定双频下的四点交换收益差主要来自轨迹，等距时三项区间均跨零。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-291
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 轨迹与推荐拆分
dataset_scope: 同一批 32 个起点，两套四点目标
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-291_202612200109
---

# 轨迹与推荐拆分

在同一搜索轨迹中按不同目标重新选择交付步，再按不同频率评分。把三个目标从高侧切换到低侧，平均六种次序的边际贡献。

| 目标 | 总差 | 轨迹 | 推荐 | 评分 |
|---|---:|---:|---:|---:|
| 固定 | 0.02171 | 0.02105 | 0.00222 | −0.00156 |
| 等距 | 0.00307 | 0.00161 | −0.00145 | 0.00291 |

固定目标下，轨迹项的探索性 95% 区间为 [0.00638,0.03698]，推荐和评分项区间均跨零。等距时轨迹项区间为 [−0.00797,0.01223]。后续宜检验哪些具体交换动作改变了后续可达结构。两批同源，四点分解不能推出全区路径效应。仅在两批原推荐结构上加密也不足以验证重新选择的中间步骤。

[方案](../../../experiments/research/EXP-INV-291-轨迹与推荐拆分.md) · [固定](../../../runs/20261220/EXP-INV-291_202612200109/fixed.csv) · [等距](../../../runs/20261220/EXP-INV-291_202612200109/symmetric.csv) · [汇总](../../../runs/20261220/EXP-INV-291_202612200109/metrics.json)
