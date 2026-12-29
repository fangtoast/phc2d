---
title: EXP-INV-629 新起点五峰设计
summary: 五峰相对单峰多开四例，未确认优于双峰。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-629
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 新起点五峰设计
dataset_scope: 87 个冻结起点各四种等面积设计，192 FEM 427 点。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-629_202612210234
---

# 新起点五峰设计

单峰、五峰取平均、双峰取最小、五峰取最小分别获得 27、27、29、31 个正宽终点。五峰取最小相对前三者的平均有符号宽度增量依次为 435、711、70，配对 98.33% 区间为 [216,711]、[545,890]、[−12,182]，单位为归一化频率百万分之一。双峰与五峰仅 18 个终点不同，第三项区间跨零，整组未通过。单峰与多峰的选址优化过程也不同，不能把差值全部归于峰数。

相对单峰新增四例，未丢失原正宽。下表按掩膜对应的两次全区搜索分解，正数表示有利于开隙。四例为事后诊断，未做独立 MPB 比较。

| 起点尾号 | 第三带峰降低 | 第四带谷升高 | 单峰宽度 | 五峰宽度 |
|---|---:|---:|---:|---:|
| 336855 | 2912 | −674 | −402 | 1836 |
| 363592 | 2258 | 2469 | −1974 | 2752 |
| 383805 | 388 | 473 | −514 | 347 |
| 415731 | 664 | 370 | −686 | 348 |

336855 的第四带谷下降，但第三带峰降低更多。415731 两个方案的最高点都在 Γ，说明开隙未必伴随最高点换位。按 626 预设继续从全部五峰终点比较限额选址。M9 分配 59.96 核时。

[逐例](../../../runs/20261221/EXP-INV-629_202612210234/contrast.csv) · [重搜](../../../runs/20261221/EXP-INV-629_202612210234/response.npz) · [核验](../../../runs/20261221/EXP-INV-629_202612210234/verified.sha256)

[方案](../../../experiments/research/EXP-INV-629-新起点五峰设计.md) · [统计](../../../runs/20261221/EXP-INV-629_202612210234/metrics.json)
