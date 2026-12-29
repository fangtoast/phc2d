---
title: EXP-INV-703 定向生成开隙与调频缺口
summary: 384 个定向生成起点中 114 个已开隙但未覆盖目标，123 个未开隙。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-703
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 定向生成开隙与调频缺口
dataset_scope: 166 历史定向生成，三个种子与 64 个共享噪声组，历史 MPB 判定。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-703_202612210652
---

# 定向生成开隙与调频缺口

| 目标 | 命中 | 目标低于下边 | 目标高于上边 | 未开隙 | 未决 |
|---|---|---|---|---|---|
| 0.44 | 91 | 30 | 17 | 52 | 2 |
| 0.49 | 48 | 41 | 26 | 71 | 6 |

两个目标上分别有 30、44 个共享噪声组出现已开隙而未覆盖的情况。对应样本到最近带边的距离中位数分别为 0.00557、0.00668。仅拉宽带隙不能直接衡量调频效果。全部 384 例保留原目标和共享组编号，下一步在相同求解设置下定位起点峰谷。此批已有历史标签，只用于迁移研究。

[逐例](../../../runs/20261221/EXP-INV-703_202612210652/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-703_202612210652/verified.sha256)

[方案](../../../experiments/research/EXP-INV-703-定向生成开隙与调频缺口.md) · [统计](../../../runs/20261221/EXP-INV-703_202612210652/metrics.json)
