---
title: EXP-INV-257 独立裕量误差复核
summary: 四轮追踪降低两种加权下的裕量和带宽高估，但新增六个带边超限。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-19
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-257
evidence_level: solver_replay
evidence_date: 2026-12-19
evidence_scope: 独立裕量误差复核
dataset_scope: 242 冻结的 16 个预留母系，243 全区 MPB 结果
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261219/EXP-INV-257_202612192224
---

# 独立裕量误差复核

均匀与四轮追踪的结构平均裕量高估为 0.000572 和 0.000282，母系等权为 0.000502 和 0.000242。带宽高估分别从 0.000605 降至 0.000327、从 0.000532 降至 0.000287。虚假开隙由 9 降至 2，裕量超限由 37 降至 30。

四轮相对均匀新增的 6 个带边超限来自两个母系，4 个最大误差在非限制侧，3 个裕量也超限。继续比较不同方向的补点能否减少遗漏。

[方案](../../../experiments/research/EXP-INV-257-独立裕量误差复核.md) · [统计](../../../runs/20261219/EXP-INV-257_202612192224/metrics.json) · [逐例](../../../runs/20261219/EXP-INV-257_202612192224/cases.csv) · [核验](../../../runs/20261219/EXP-INV-257_202612192224/verification.log)
