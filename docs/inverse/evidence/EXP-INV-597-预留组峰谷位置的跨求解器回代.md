---
title: EXP-INV-597 预留组峰谷位置的跨求解器回代
summary: 预留组 300 个方案终点补入 MPB 峰谷坐标后 FEM 正负未变，仅平均方案一例与 MPB 名义异号。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-597
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 预留组峰谷位置的跨求解器回代
dataset_scope: 593 的 75 个预留起点，各四个终点，含重复方案
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-597_202612202357
---

# 预留组峰谷位置的跨求解器回代

单峰、五峰平均、双峰最小、五峰最小在 427 点 FEM 上的正宽数依次为 18、23、25、25，加入各自 MPB 终点峰谷坐标后不变。第三带峰升高超过 0.00001 的分别有 7、5、5、5 例，第四带谷均没有超过该幅度的下探。

仅 194135 的五峰平均方案名义异号，FEM 宽度 −0.000230，MPB 为 +0.0000067。补点不能消除该处差异。此处仅核验 589 的终点，595 产生的不同掩膜不在其中。保守新开隙沿用 593。

[逐例](../../../runs/20261220/EXP-INV-597_202612202357/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-597_202612202357/verified.sha256)

[方案](../../../experiments/research/EXP-INV-597-预留组峰谷位置的跨求解器回代.md) · [统计](../../../runs/20261220/EXP-INV-597_202612202357/metrics.json)
