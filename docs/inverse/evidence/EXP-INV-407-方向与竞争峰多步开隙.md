---
title: EXP-INV-407 方向与竞争峰多步开隙
summary: 四点八步联合正宽 30 例，固定峰谷 29 例，平均差未通过
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-407
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 方向与竞争峰多步开隙
dataset_scope: 404 同批 71 个 B3–B4 临界起点，四点有限元开发验证
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-407_202612201000
---

# 方向与竞争峰多步开隙

八步搜索后，联合方法在 71 个起点中得到 30 个四点正宽终点。原始正宽 1 例，404 一步联合正宽 4 例，均保留。八步比一步多 26 例，同时增加了求解次数与允许增料量。59 条联合路径选中第八步。

按起点配对，平均宽度差以归一化频率的百万分之一计，区间为 98.33%。联合相对场扰动近似（25 例）为 +438 [122,727]，相对等向响应（25 例）为 +477 [163,782]。相对固定峰谷（29 例）新增 4 例且丢失 3 例，平均差 −139 [−509,232]。预设联合优势未通过。应先检查这七例分歧的全区极值，再判断多步重选峰位的作用。

四点为 Γ、X、Y、M，128 网格选取沿途最优状态，192 网格复算。未覆盖全布里渊区，正宽仅为筛查结果。

[逐例](../../../runs/20261220/EXP-INV-407_202612201000/choices.csv) · [核验](../../../runs/20261220/EXP-INV-407_202612201000/verified.sha256)

[方案](../../../experiments/research/EXP-INV-407-方向与竞争峰多步开隙.md) · [统计](../../../runs/20261220/EXP-INV-407_202612201000/metrics.json)
