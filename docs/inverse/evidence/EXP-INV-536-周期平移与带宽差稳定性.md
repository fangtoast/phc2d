---
title: EXP-INV-536 周期平移与带宽差稳定性
summary: 七个翻转样本的带宽差在 160 网格均对周期平移敏感，128 和 192 对四种平移完全一致。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-536
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 周期平移与带宽差稳定性
dataset_scope: 534 中发生过翻转的七对结构，固定峰谷位置，MPB 128、160、192
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-536_202612201925
---

# 周期平移与带宽差稳定性

同一掩膜在两个周期方向分别平移零格或一格。零平移复算逐值一致。128、192 的带宽差在四种平移下均不变。160 网格下七对均出现正负翻转，平均极差 132.2，全部通过预设的额外敏感性判据。下表为 160 网格交互减关闭交互的宽度差，单位为归一化频率的百万分之一。

| 晶胞 | 原始 | 移一行 | 移一列 | 两向都移 | 四次均值 |
|---|---:|---:|---:|---:|---:|
| 15719 | −17.8 | −25.3 | 36.1 | 31.2 | 6.0 |
| 34322 | −37.3 | 0.0 | 10.4 | 70.1 | 10.8 |
| 36044 | −58.7 | 86.4 | 129.1 | 236.2 | 98.3 |
| 50355 | 15.1 | 25.2 | −39.2 | −21.5 | −5.1 |
| 66555 | 2.7 | 1.7 | −25.2 | −32.2 | −13.3 |
| 80573 | −41.4 | 25.0 | 15.5 | 57.8 | 14.2 |
| 52034 | 42.9 | −136.6 | 126.7 | −19.4 | 3.4 |

周期平移保留几何及本征频率。160 档的优劣翻转包含离散化影响，不能当作几何规律。四次平均后六对更接近相邻整数档均值，52034 例外。七对来自按翻转筛选的子组，发生率不能外推。后续宜在像素对齐网格独立复核，保留原预设数值检查及其未决样本。

[逐例](../../../runs/20261220/EXP-INV-536_202612201925/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-536_202612201925/verified.sha256)

[方案](../../../experiments/research/EXP-INV-536-周期平移与带宽差稳定性.md) · [统计](../../../runs/20261220/EXP-INV-536_202612201925/metrics.json)
