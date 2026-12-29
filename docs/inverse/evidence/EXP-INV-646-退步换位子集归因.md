---
title: EXP-INV-646 退步换位子集归因
summary: 441348 七次换位在所有组合中均不利，311359 仍有 54 种子集改善。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-646
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 退步换位子集归因
dataset_scope: 634 六个退步起点，每组七对等面积换位的 128 种组合，192 FEM 固定测点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-646_202612210355
---

# 退步换位子集归因

441348 在起点和全换位终点的第三带竞争峰位置均为 (−0.27083, 0.02462)。相对两个原第三带锚点中的较高者，该峰从高出 239 增至高出 4833，单位为归一化频率百万分之一。起点原先已漏掉更高的位置。每对换位在其余六对的 64 种搭配下都使固定测点带宽下降。

以零起算的行列表示，增料 (14,24)、减料 (51,0) 这对换位的平均损失最大。原锚点带宽贡献 +356，竞争峰相对高度增加 1111，合并测点后的带宽贡献 −755。这是整对换位的平均边际贡献，单独增料或减料的影响还未拆开。

| 起点尾号 | 固定点带宽优于原样的组合数 | 原锚点平均贡献正、合并后负的换位数 |
|---|---:|---:|
| 311359 | 54 | 7 |
| 332145 | 70 | 4 |
| 345049 | 56 | 4 |
| 350347 | 74 | 4 |
| 402834 | 57 | 4 |
| 441348 | 0 | 7 |

311359 的七对换位中有六对单独使用时改善带宽，加入其余六对后七对的末次贡献均为负。该例有组合依赖。647 对各组固定点最优真子集做全区复查，检验收益保留情况。

[换位贡献](../../../runs/20261221/EXP-INV-646_202612210355/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-646_202612210355/verified.sha256)

[方案](../../../experiments/research/EXP-INV-646-退步换位子集归因.md) · [统计](../../../runs/20261221/EXP-INV-646_202612210355/metrics.json)
