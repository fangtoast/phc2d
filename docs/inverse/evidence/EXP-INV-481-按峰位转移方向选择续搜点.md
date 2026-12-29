---
title: EXP-INV-481 按峰位转移方向选择续搜点
summary: 第三带峰从四点移到四点外的 15 例全部受益于更新，反向保留旧峰只改变 29967。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-481
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 按峰位转移方向选择续搜点
dataset_scope: 460 两法共同有效的 76 对全区 MPB 终点，事后回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-481_202612201604
---

# 按峰位转移方向选择续搜点

第三带峰移出四个固定参考点时，四点仍在查询集合里，更新邻域可以补充原来没有覆盖的位置。反方向移动时，换掉旧邻域则可能丢掉仍有竞争力的旧峰。

| 旧峰至中途峰 | 起点数 | 更新增宽 / 退步 | 更新减固定平均宽度 |
|---|---:|---:|---:|
| 四点内至四点外 | 15 | 15 / 0 | +0.001331 |
| 四点外至四点内 | 3 | 0 / 1 | −0.000844 |
| 均在四点外 | 23 | 14 / 5 | +0.000230 |
| 均在四点内 | 35 | 0 / 0 | 0 |

只在回到四点时保留旧峰邻域，保守正宽仍为 58。相对固定法平均增宽 0.000332，双侧 97.5% 区间 [0.000140, 0.000568]。相对更新法只多 0.000033，区间 [0, 0.000133]，未通过联合判据。排除 29967 后相对更新法的差恰为零。

四个新增正宽都来自第一组。该组和 29967 均参与提出假设，需要在新起点上预先按移动方向分组验证。

[逐例分支](../../../runs/20261220/EXP-INV-481_202612201604/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-481_202612201604/verified.sha256)

[方案](../../../experiments/research/EXP-INV-481-按峰位转移方向选择续搜点.md) · [统计](../../../runs/20261220/EXP-INV-481_202612201604/metrics.json)
