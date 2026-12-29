---
title: EXP-INV-864 调频闭隙与场能量失衡
summary: 38 条闭隙路径中 37 条固定原峰谷已闭合，另 1 条由共同网格换位转为闭隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-864
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 调频闭隙与场能量失衡
dataset_scope: 855 的 360 个开发起点，每方向两条路径，近远位置共享追加的二十点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-864_202612212326
---

# 调频闭隙与场能量失衡

四点到二十四点，增加介质有 34 条闭隙路径，来自 18 个起点。移除介质有 4 条，来自 3 个起点。合并去重为 20 个起点。302 增料远点例固定原峰谷后剩余宽度 0.000198，共同网格重选后为 −0.001518。38 条中没有四点起始宽度因加密改变超过 1e−12 的情况。

用刚性平移、原场能量差和方向模型预测宽度变化，增料平均绝对误差依次为 2558、469、219，减料为 1075、197、251，单位为归一化频率百万分之一。两种场方法相对刚性平移均通过预设区间。增料 720 条路径有 680 条变窄，不能单看方向命中。给定四点实算宽度，能量差在增料中检出 34 条、误报 4 条，在减料中检出 3 条、误报 0 条。这些结果包含相同起点的重复路径，须在新锚点复核。

[逐例](../../../runs/20261221/EXP-INV-864_202612212326/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-864_202612212326/verified.sha256)

[方案](../../../experiments/research/EXP-INV-864-调频闭隙与场能量失衡.md) · [统计](../../../runs/20261221/EXP-INV-864_202612212326/metrics.json)
