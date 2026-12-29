---
title: EXP-INV-576 独立起点原样峰谷定位
summary: 97 个独立原样均闭隙，四个高对称点漏掉 39 个第三带峰
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-576
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 独立起点原样峰谷定位
dataset_scope: 575 全部 97 个新起点，B3–B4 TE，192 FEM 365 点
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-576_202612202217
---

# 独立起点原样峰谷定位

以 17×17 全区、四个高对称点和四轮加密为参照，四个高对称点漏掉 39/97 个更高的第三带峰，最大低估 0.01535。没有第四带谷差超过 1e−7。全体起点均为非正宽。

保留 97 个起点，沿用预先规定的原样峰谷位置进行互补分组和设计对照。采样定位仍可能遗漏其他极值，终点需重新搜索带边。

[峰谷坐标](../../../runs/20261220/EXP-INV-576_202612202217/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-576_202612202217/verified.sha256)

[方案](../../../experiments/research/EXP-INV-576-独立起点原样峰谷定位.md) · [统计](../../../runs/20261220/EXP-INV-576_202612202217/metrics.json)
