---
title: EXP-INV-464 等场强增料邻接干预
summary: 匹配初始场能量后，两邻增料点平均使第三带频率下降更多，256 网格有 54/78 组同向。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-464
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 等场强增料邻接干预
dataset_scope: 452 的 78 个 B3–B4 共同起点，单点增料，固定中途峰位，双网格 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-464_202612201459
---

# 等场强增料邻接干预

在相同晶胞中，挑选初始第三带局部场能量相差不超过 5% 的两个空气位置，各自增加一个介质像素。一个位置正交接触一格介质，另一个接触两格。以下数值为原峰位的平均频率降幅，单位为归一化频率的百万分之一。

| 网格 | 一邻 | 两邻 | 额外降幅 | 扣除一阶预测差后 | 扣除后 98.75% 配对区间 |
|---|---:|---:|---:|---:|---:|
| 192 | 215.4 | 268.4 | 53.0 | 52.4 | [34.8, 70.4] |
| 256 | 216.7 | 268.1 | 51.4 | 50.8 | [32.8, 69.1] |

四项检验通过。两档网格各有 54 组同向。事后检查发现，256 网格中两格介质相邻成角时有 49/73 组同向，相对两侧时为 5/5。后者样本太少，无法判断两种形状谁更有利。

本批数据支持邻接信息补充原场能量，尚未分离方向、周围边界等其他因素，也未证明整个带隙变宽。[465](../../../experiments/research/EXP-INV-465-邻接校准指导等面积选址.md) 将平均降幅比用于选址。

[逐例配对](../../../runs/20261220/EXP-INV-464_202612201459/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-464_202612201459/verified.sha256) · [邻接形状](../../../runs/20261220/EXP-INV-464_202612201459/angle.csv) · [形状核验](../../../runs/20261220/EXP-INV-464_202612201459/angle.sha256)

[方案](../../../experiments/research/EXP-INV-464-等场强增料邻接干预.md) · [统计](../../../runs/20261220/EXP-INV-464_202612201459/metrics.json)
