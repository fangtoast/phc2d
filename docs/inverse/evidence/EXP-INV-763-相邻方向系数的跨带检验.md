---
title: EXP-INV-763 相邻方向系数的跨带检验
summary: 相邻交互的两个方向系数异号，过零占比随能带和增减方向变化。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-763
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 相邻方向系数的跨带检验
dataset_scope: 702 已见起点的单一同向接触。740 只看原样输入。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-763_202612210943
---

# 相邻方向系数的跨带检验

两相邻位置沿连线和垂直连线的磁场梯度能量之和分别乘原频率。用两者线性组合拟合双换位相对于单独叠加的额外频移。四组无截距拟合均为平行系数正、垂直系数负。

| 方向 | 带号 | 平行系数 | 垂直系数 | 平行占比过零点 | 跨带总量误差 | 跨带方向误差 | 同带方向误差 |
|---|---|---:|---:|---:|---:|---:|---:|
| 新增 | 3 | 0.232 | −0.692 | 74.9% | 49.38 | 8.10 | 6.26 |
| 新增 | 4 | 0.254 | −0.613 | 70.7% | 104.66 | 22.88 | 18.46 |
| 移除 | 3 | 0.370 | −0.256 | 40.9% | 24.59 | 14.36 | 8.87 |
| 移除 | 4 | 0.608 | −0.258 | 29.8% | 51.96 | 8.40 | 4.55 |

误差为留一起点的平均绝对误差，单位为归一化频率的百万分之一。跨带表示仅用另一条带训练，四组方向模型相对总量的降幅探索性区间均为正。第四带减第三带的过零点差异在新增和移除时的配对 95% 区间分别为 [−13.36,−1.24] 和 [−15.41,−5.91] 个百分点。阈值取决于无截距拟合与样本。

740 的 384 个起点中，按表中顺序有 124、207、165、81 例原峰谷处局部频率加权能量超出对应训练最大值。764 锁定分带与合并预测，另报超范围结果。

[逐例](../../../runs/20261221/EXP-INV-763_202612210943/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-763_202612210943/verified.sha256)

[方案](../../../experiments/research/EXP-INV-763-相邻方向系数的跨带检验.md) · [统计](../../../runs/20261221/EXP-INV-763_202612210943/metrics.json)
