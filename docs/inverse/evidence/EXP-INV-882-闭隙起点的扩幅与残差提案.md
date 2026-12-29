---
title: EXP-INV-882 闭隙起点的扩幅与残差提案
summary: 119 个闭隙起点新增 211 个待复算掩膜，网络与同池物理评分有 42 次不同选择。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-882
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 闭隙起点的扩幅与残差提案
dataset_scope: 862 原样和九项候选均闭隙的开发子集。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-882_202612220835
---

# 闭隙起点的扩幅与残差提案

先复现原逐点开隙路径。放宽到 48 点后 85 个起点改变推荐。保持 24 点上限时，每例候选数量中位数为 51，物理、岭回归、网络相对原推荐分别改变 81、91、94 次。网络与岭回归有 21 次不同选择。此处仅确认新提案和重载身份，实际收益待 883。

[逐例](../../../runs/20261222/EXP-INV-882_202612220835/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-882_202612220835/verified.sha256)

[方案](../../../experiments/research/EXP-INV-882-闭隙起点的扩幅与残差提案.md) · [统计](../../../runs/20261222/EXP-INV-882_202612220835/metrics.json)
