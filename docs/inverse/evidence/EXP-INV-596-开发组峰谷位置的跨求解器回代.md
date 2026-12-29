---
title: EXP-INV-596 开发组峰谷位置的跨求解器回代
summary: 48427 的正宽来自第三带漏峰，补入 MPB 峰谷坐标后 FEM 与 MPB 的带宽差降至 0.0000144。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-596
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 开发组峰谷位置的跨求解器回代
dataset_scope: 97 个开发起点，单峰与五峰各 97 个终点，93 个共同有效起点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-596_202612202356
---

# 开发组峰谷位置的跨求解器回代

48427 的五峰终点在 427 点 FEM 中宽度 +0.001201。把 MPB 找到的两个位置交给相同 FEM 求解，第三带最高频率升高 0.002458，第四带最低频率不变，宽度变成 −0.001257，与 MPB 的 −0.001243 同号。原网格漏掉了更高的峰。

在 93 个共同有效起点上，单峰 FEM 正宽数从 23 变为 22，与 MPB 名义宽度异号从 2 减至 1。五峰正宽数从 28 变为 26，异号从 3 减至 1。剩余差异可能包含离散化和采样影响。此处借用了终点的 MPB 坐标，不能当成选址成绩，也不改变 585 的保守判定。597 在预留组复查。

[逐例分解](../../../runs/20261220/EXP-INV-596_202612202356/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-596_202612202356/verified.sha256)

[方案](../../../experiments/research/EXP-INV-596-开发组峰谷位置的跨求解器回代.md) · [统计](../../../runs/20261220/EXP-INV-596_202612202356/metrics.json)
