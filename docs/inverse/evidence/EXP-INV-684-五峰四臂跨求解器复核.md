---
title: EXP-INV-684 五峰四臂跨求解器复核
summary: 五峰取最不利值改善平均带宽，保守开隙数少于双峰。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-684
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 五峰四臂跨求解器复核
dataset_scope: 120 组中 117 组共同有效。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-684_202612210600
---

# 五峰四臂跨求解器复核

单峰、五峰均值、双峰和五峰最不利值分别保守开隙 29、29、34、33 组。末者相对前三者带宽平均提高 577.47、429.98、78.29 个归一化频率百万分之一，98.33% 区间下界 383.39、290.39、7.34。超过数值界的胜负分别为 37 比 0、44 比 6、6 比 0。开隙数未同时保持，保留双峰对照。

[逐例](../../../runs/20261221/EXP-INV-684_202612210600/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-684_202612210600/verified.sha256)

[方案](../../../experiments/research/EXP-INV-684-五峰四臂跨求解器复核.md) · [统计](../../../runs/20261221/EXP-INV-684_202612210600/metrics.json)
