---
title: EXP-INV-883 闭隙提案全区复核
summary: 119 个困难起点中，放宽到 48 格后有两例有限元开隙，神经残差未超过岭回归。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-22
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-883
evidence_level: solver_replay
evidence_date: 2026-12-22
evidence_scope: 闭隙提案全区复核
dataset_scope: 882 锁定的 119 个起点，44 组，211 个新增掩膜。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261222/EXP-INV-883_202612220836
---

# 闭隙提案全区复核

原方案均闭隙。增加分散修改上限后，46 号改动 36 格、72 号改动 32 格，重搜后相对带宽分别为 0.001648 和 0.000581。较原方案平均有符号相对带宽增加 0.000441，校正区间 [0.000317, 0.000572]。仍有 117 例闭隙。

固定 24 格上限，同池物理、岭回归和神经网络分别开隙 0、1、1 例。两种残差均选中 46 号。网络相对同池物理、岭回归的带宽差区间均跨零。保留开发回放，不据此推断加工效果，未新增独立 MPB 批次。

[逐例](../../../runs/20261222/EXP-INV-883_202612220836/contrast.csv) · [核验](../../../runs/20261222/EXP-INV-883_202612220836/verified.sha256)

[方案](../../../experiments/research/EXP-INV-883-闭隙提案全区复核.md) · [统计](../../../runs/20261222/EXP-INV-883_202612220836/metrics.json)
