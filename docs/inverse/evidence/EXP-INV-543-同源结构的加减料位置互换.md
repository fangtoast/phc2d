---
title: EXP-INV-543 同源结构的加减料位置互换
summary: 59410 的投影差主要取决于原结构。固定动作后两分支的反转仍分别发生在第 10 步和第 46 至 55 步。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-543
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 同源结构的加减料位置互换
dataset_scope: 59410 两个同源原结构、两种加料集合与两种去料集合交叉，64 步逆介电常数插值
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-543_202612202013
---

# 同源结构的加减料位置互换

在 59410 两分支间交叉原结构和操作位置，原结构对终点投影差的影响最大。原结构相差 16 格，两个 24 格操作有 22 格重合。组合后的所有路径都只反转一次，两个网格的反转步数一致。

| 原结构 | 加料与去料均取形状 | 仅去料换成交互 | 仅加料换成交互 | 两者均取交互 |
|---|---:|---:|---:|---:|
| 形状 | 10 | 10 | 10 | 10 |
| 交互 | 55 | 47 | 54 | 46 |

响应取原第三带模态在终点第四带与第三带的投影权重之差。256 网格从形状换成交互时，原结构的平均效应为 −0.3151，加料位置为 +0.0019，去料位置为 +0.0209。原结构在四种固定动作下均使响应降低，192 网格也满足判据。

八条加密路径都通过相邻步与双模连续性判据。542 的形状分支联合路径先前在 32 步下未通过，说明相邻步重叠对离散步长敏感。下一步在原结构差异位置逐对交换，检查是否存在少数主导位置。

[逐例](../../../runs/20261220/EXP-INV-543_202612202013/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-543_202612202013/verified.sha256)

[方案](../../../experiments/research/EXP-INV-543-同源结构的加减料位置互换.md) · [统计](../../../runs/20261220/EXP-INV-543_202612202013/metrics.json)
