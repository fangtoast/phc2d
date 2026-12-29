---
title: EXP-INV-691 四臂带宽排序校准
summary: 几何校准降低带宽误差，四臂重排未超过固定五峰最小。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-691
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 四臂带宽排序校准
dataset_scope: 629 和 675 的 207 个已见临界起点，192 FEM 已算候选回放。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-691_202612210627
---

# 四臂带宽排序校准

两批校准重排均未通过预设比较。下表中原始与校准只改变评分，候选都来自原有校准选址。误差和相对组内最优的平均损失均以归一化频率百万分之一计。

| 起点 | 带宽误差，原始 → 校准 | 相对五峰宽差误差，原始 → 校准 | 平均损失，原始 / 校准 / 固定五峰最小 | 开隙数，原始 / 校准 / 固定五峰最小 / 事后最优 |
|---|---|---|---|---|
| 87 | 1728 → 1375 | 241 → 209 | 55.79 / 40.34 / 35.89 | 31 / 31 / 31 / 31 |
| 120 | 2028 → 1613 | 306 → 284 | 83.42 / 80.05 / 83.25 | 37 / 37 / 38 / 38 |

两批校准相对原始评分的平均宽差区间均跨零。固定五峰最小已覆盖这四臂能打开的全部带隙。要检验校准能否带来新的开隙机会，需从生成修改方案时就去掉校准，再做物理比较。

[逐例](../../../runs/20261221/EXP-INV-691_202612210627/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-691_202612210627/verified.sha256)

[方案](../../../experiments/research/EXP-INV-691-四臂带宽排序校准.md) · [统计](../../../runs/20261221/EXP-INV-691_202612210627/metrics.json)
