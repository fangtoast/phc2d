---
title: EXP-INV-642 换位选址损失分解
summary: 311359 两侧带边都移出原锚点，三处响应叠加误差较小。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-642
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 换位选址损失分解
dataset_scope: 634 的方向限额和全边界法，87 个起点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-642_202612210334
---

# 换位选址损失分解

311359 起始全区带宽 919。两种方法都选出同一终点。原锚点上的预测和实算宽度分别为 3774、3737，全区宽度为 −138。相对起点的预测收益为 2701，三锚点实算收益 2664，全区实际下降 1057。误差中 37 来自非加性，1432 来自遗漏的第三带峰，2289 来自遗漏的第四带谷。单位为归一化频率百万分之一。

原先三处都在第二坐标为零的线上，终点的第三带峰和第四带谷分别位于 (0,−0.5)、(−0.5,−0.5)。这说明即便单点叠加在原位置非常准确，也可能漏掉限制带宽的新位置。

方向限额法的六个退步起点中，平均非加性损失为 218，第三带和第四带遗漏损失分别为 1612、453。全组对应均值为 189、225、19。下一步检验增加固定高对称点能否减少误选，保留独立 MPB 验证与原冻结方案。

[逐例损失分解](../../../runs/20261221/EXP-INV-642_202612210334/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-642_202612210334/verified.sha256)

[方案](../../../experiments/research/EXP-INV-642-换位选址损失分解.md) · [统计](../../../runs/20261221/EXP-INV-642_202612210334/metrics.json)
