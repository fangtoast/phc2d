---
title: EXP-INV-475 双带邻接校准等面积设计
summary: 两条带共用 1.24 系数比只修正第三带平均少增宽 65.1 个百万分之一。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-475
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 双带邻接校准等面积设计
dataset_scope: 452 开发集 78 个相同起点，五步等面积交换，287 点 FEM。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-475_202612201550
---

# 双带邻接校准等面积设计

直接更新、仅第三带两邻校准、双带两邻校准分别有 62、63、63 个正宽终点。两种校准均比直接更新增加 30165、47419，失去 73783。

以下差值为双带校准减对照，单位为归一化频率的百万分之一。

| 对照 | 第三带峰差 | 第四带谷差 | 宽度差 | 双侧 97.5% 区间 | 改善 / 退步 |
|---|---:|---:|---:|---:|---:|
| 直接更新 | 13.2 | 26.6 | 13.5 | [−46.5, 73.5] | 38 / 37 |
| 仅校准第三带 | 227.9 | 162.9 | −65.1 | [−125.7, −10.2] | 19 / 41 |

统一修正两条带以后，选出的结构虽然抬高了第四带谷，第三带峰却抬得更多。双带校准没有通过收益判据。473 的第四带局部响应差异不足以支持直接共用系数。保留只校准第三带作为后续对照。

[逐例宽度](../../../runs/20261220/EXP-INV-475_202612201550/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-475_202612201550/verified.sha256)

[方案](../../../experiments/research/EXP-INV-475-双带邻接校准等面积设计.md) · [统计](../../../runs/20261220/EXP-INV-475_202612201550/metrics.json)
