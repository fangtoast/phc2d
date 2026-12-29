---
title: EXP-INV-462 局部边界与多峰响应迁移
summary: 局部几何校准使频移误差比仅分增减校准下降 8.3%，正宽数仍为 60。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-462
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 局部边界与多峰响应迁移
dataset_scope: 444 的 19 组训练，452 的 78 组已知终点回放，第三和第四带
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-462_202612201456
---

# 局部边界与多峰响应迁移

把起点场响应按增减料分开校准，再加入每个位置的异相四邻比例和共同改动四邻比例。两带同点频移平均绝对误差从 0.001008 降到 0.000924。平均下降 0.000084，配对 98⅓% 区间为 [0.000036, 0.000134]。

| 选择依据 | 平均有符号宽度 | 287 点正宽 |
|---|---:|---:|
| 原始一阶估计 | 0.007856 | 60 |
| 分增减校准 | 0.007840 | 60 |
| 加入局部几何 | 0.007847 | 60 |
| 始终更新 | 0.007919 | 62 |

三种模型都选对了 29967 的较宽终点。更新方案在旧中心的第三带频率实际增加 0.001475，当前中心下降 0.005228，局部模型预测分别为 +0.001259 和 −0.005814。但三种模型都放弃了 73783、80358 的正宽终点。局部模型相对分增减校准和始终更新的宽度差区间均跨零，未通过设计判据。

[逐例](../../../runs/20261220/EXP-INV-462_202612201456/contrast.csv) · [系数](../../../runs/20261220/EXP-INV-462_202612201456/weights.json) · [核验](../../../runs/20261220/EXP-INV-462_202612201456/verified.sha256)

[方案](../../../experiments/research/EXP-INV-462-局部边界与多峰响应迁移.md) · [统计](../../../runs/20261220/EXP-INV-462_202612201456/metrics.json)
