---
title: EXP-INV-449 原样选点识别终点漏峰
summary: 追加一个原样选出的对角点，纠正 14 次假正宽中的 6 次，优于等半径轴向点。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-449
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 原样选点识别终点漏峰
dataset_scope: 448 全部 78 个原十三点法终点的 FEM 频谱回放
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-449_202612201345
---

# 原样选点识别终点漏峰

以 278 点宽度为参考，四个高对称点假正宽 14 个。另加原样选出的轴向点仍有 14 个，改加原样第三带较高的对角点剩 8 个，另一个对角点仍有 14 个。

轴向法和对角法的平均宽度高估分别为 0.002469 和 0.001580。配对改善 0.000889，95% 区间 [0.000458, 0.001374]。两法第四带漏谷误差相同，差异来自第三带漏峰。通过预设判据，但单点未消除全部误判。

[455](../../../experiments/research/EXP-INV-455-新起点对角预警全区复核.md) 将核对这些估计与 MPB 全区宽度的差异。

[逐例选点与宽度](../../../runs/20261220/EXP-INV-449_202612201345/probe.csv) · [核验](../../../runs/20261220/EXP-INV-449_202612201345/verified.sha256)

[方案](../../../experiments/research/EXP-INV-449-原样选点识别终点漏峰.md) · [统计](../../../runs/20261220/EXP-INV-449_202612201345/metrics.json)
