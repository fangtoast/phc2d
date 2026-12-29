---
title: EXP-INV-678 窗口限额换位路径
summary: 方向预选后复算 3840 个位置，得到 839 对等面积换位。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-678
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 窗口限额换位路径
dataset_scope: B3–B4 TE 正方晶格 1/8.9，120 个起点每组 32 处。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-678_202612210538
---

# 窗口限额换位路径

每组在三个锚点复算 32 处单点反转与原样，原样频率最大偏差为零。119 组得到七对换位，一组得到六对。M9 分配 15.38 核时。按 672 预设方案进入 679，仍允许保留原样。此处没有比较组合后的带宽。

[逐组路径](../../../runs/20261221/EXP-INV-678_202612210538/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-678_202612210538/verified.sha256)

[方案](../../../experiments/research/EXP-INV-678-窗口限额换位路径.md) · [统计](../../../runs/20261221/EXP-INV-678_202612210538/metrics.json)
