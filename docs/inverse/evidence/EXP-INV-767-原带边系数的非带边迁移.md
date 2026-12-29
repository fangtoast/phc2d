---
title: EXP-INV-767 原带边系数的非带边迁移
summary: 带边训练的方向模型在四组非主极值测点上均优于总量模型。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-767
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 原带边系数的非带边迁移
dataset_scope: 702 已见起点整组留出，原带边以外的 5684 个候选与波矢组合。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-767_202612210956
---

# 原带边系数的非带边迁移

使用另一批起点的原峰谷拟合，预测留出起点的其他波矢。误差按测点、候选、起点依次平均，单位为归一化频率的百万分之一。

| 位置 | 测点数 | 总量误差 | 方向误差 | 降幅 98.75% 区间 | 实算变号中两侧各预测对至少一点 |
|---|---:|---:|---:|---:|---:|
| 新增第三带 | 1493 | 19.21 | 5.57 | [8.59,19.54] | 101/107 |
| 新增第四带 | 1684 | 55.38 | 13.22 | [27.73,63.62] | 116/116 |
| 移除第三带 | 1260 | 37.69 | 12.74 | [20.37,30.19] | 78/82 |
| 移除第四带 | 1247 | 34.89 | 8.49 | [19.92,33.96] | 77/83 |

变号按同一修改同一带出现正负交互频移统计，过零死区为一百万分之一。最后一列没有要求每个波矢都判对。768 直接检验选址。

[逐例](../../../runs/20261221/EXP-INV-767_202612210956/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-767_202612210956/verified.sha256)

[方案](../../../experiments/research/EXP-INV-767-原带边系数的非带边迁移.md) · [统计](../../../runs/20261221/EXP-INV-767_202612210956/metrics.json)
