---
title: EXP-INV-544 原结构差异的双向配对干预
summary: 59410 单对交换在 256 网格正向和逆向分别改变原结构间投影差的 63.9% 和 71.2%。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-544
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 原结构差异的双向配对干预
dataset_scope: 59410 同源两分支，原结构各 64 个等面积交换，固定 12 格形状分支动作与远端波矢
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-544_202612202017
---

# 原结构差异的双向配对干预

以零起始行列表示，在形状侧去掉 (30,24) 的介质并在 (39,9) 加料，终点投影差降低约 0.202。在交互侧反向交换，终点投影差上升约 0.225。两边都固定形状分支的后续 12 格交换。主响应为原第三带在终点第四带和第三带上的投影权重之差。

| 网格 | 正向差占原差 | 逆向差占原差 | 正向后 1/4 档投影差 | 逆向后 1/4 档投影差 |
|---|---:|---:|---:|---:|
| 192 | 64.2% | 71.6% | −0.0805 | +0.0567 |
| 256 | 63.9% | 71.2% | −0.0790 | +0.0568 |

候选按形状侧 192 网格的 64 对中最强者选出，跨网格双向均通过 25% 判据。两因素响应矩阵中去料位置解释的中心化平方和约 49%，加料位置约 50% 至 51%，非加性残差不足 0.3%。两点的位置选择均有作用，尚无明显的特殊协同效应。

这是同一原结构族、固定远端波矢的干预结果。下一步检查将该对交换放入其他加减料组合后能否稳定改变反转时机，并与带宽收益分开验证。

[逐例](../../../runs/20261220/EXP-INV-544_202612202017/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-544_202612202017/verified.sha256)

[方案](../../../experiments/research/EXP-INV-544-原结构差异的双向配对干预.md) · [统计](../../../runs/20261220/EXP-INV-544_202612202017/metrics.json)
