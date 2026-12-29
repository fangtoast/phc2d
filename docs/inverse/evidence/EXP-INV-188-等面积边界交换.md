---
title: EXP-INV-188 等面积边界交换
summary: 按两点场响应差选择交换位置，六组竞争值均可双向改变。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-188
evidence_level: physical_validation
evidence_date: 2026-12-19
evidence_scope: 等面积边界交换
dataset_scope: 三例与最近对照，固定两点，双网格 FEM
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-188_202612191535
---

# 等面积边界交换

等量移动介质时，交换位置所在的两种电磁场分布有助于预测哪个波矢占优。在 64 和 128 两级网格上，按母体场响应差选出的两个极端方案，在六个结构中均分别提高和降低了竞争值。三个最近对照也表现出相同方向，因此这一现象仍不足以解释反例为何出现。

| 案例 | 原样 | 增强偏移 | 削弱偏移 | 局部密度高减低 | 对角差大减小 |
|---|---:|---:|---:|---:|---:|
| 206 | 0.008685 | 0.009744 | 0.007208 | +0.001366 | +0.001178 |
| 774 | 0.000473 | 0.002067 | −0.005126 | −0.001278 | +0.000246 |
| 776 | 0.002192 | 0.002552 | 0.001167 | +0.000447 | +0.000426 |

表中使用 128 网格。正竞争值表示偏移点胜过原参考点。774 的两处 B4 排序可以翻转。局部密度方向在 774 相反，且三个反例的所有入选交换的添入处密度都低于移出处，不能据此推断向更稠密处移动的效果。对角差排序在三例中同向，在对照 660 和 639 上反向。每次交换都改变多个特征，还需单独控制场响应与几何差。

每个方案都交换两块 2×2 区域。各编辑间面积、周长、两相连通分量数和贯通秩一致，周长比原样多八条像素边。42 个方案对应 39 个不同子体。M9 分配 8 核 49 秒，WSL Ubuntu meep_env 核验 84 条记录。下一步用 MPB 检验两点排序与四点竞争，再追踪全区极值。

[方案](../../../experiments/research/EXP-INV-188-等面积边界交换.md) · [逐例](../../../runs/20261219/EXP-INV-188_202612191535/cases.csv) · [统计](../../../runs/20261219/EXP-INV-188_202612191535/metrics.json) · [核验](../../../runs/20261219/EXP-INV-188_202612191535/verification.log)
