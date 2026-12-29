---
title: EXP-INV-472 新起点介电反差与能量重分布
summary: 66 对新位置复现反差放大现象，半程两邻位置局部能量占比平均升至原值的 1.37 倍。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-472
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 新起点介电反差与能量重分布
dataset_scope: 467 的 66 对匹配位置，固定第三带峰位、256 网格 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-472_202612201539
---

# 新起点介电反差与能量重分布

独立于 470 的 67 个新起点中，66 组满足 467 的匹配要求。原结构和完整填充沿用同一对位置。在初始一阶预测归一化后，两邻相对一邻的额外频降随介电反差提高而扩大。

| 对数反差进度 | 一邻归一化频降 | 两邻归一化频降 | 一邻局部能量占比倍数 | 两邻局部能量占比倍数 |
|---|---:|---:|---:|---:|
| 2% | 1.004 | 1.009 | 1.008 | 1.019 |
| 25% | 1.036 | 1.112 | 1.053 | 1.218 |
| 50% | 1.034 | 1.207 | 0.995 | 1.373 |
| 100% | 0.940 | 1.299 | 未计算 | 未计算 |

三项比较各有 55/66 组同向，双侧 98.33% 区间均高于零。完整填充两邻减一邻的归一化频降差为 0.359 [0.290, 0.425]，比最弱干预扩大 0.354 [0.286, 0.418]，半程局部能量占比倍数差为 0.378 [0.303, 0.449]。

新起点复现了初始场相近、有限反差下局部能量和频降分开的现象。邻接数与边界方向等因素尚未分离。结果与 467 共享起点，不能重复计数。设计收益由 468 独立评价。

[逐例数据](../../../runs/20261220/EXP-INV-472_202612201539/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-472_202612201539/verified.sha256)

[方案](../../../experiments/research/EXP-INV-472-新起点介电反差与能量重分布.md) · [统计](../../../runs/20261220/EXP-INV-472_202612201539/metrics.json)
