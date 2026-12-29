---
title: EXP-INV-768 逐波矢校正与双换位决策
summary: 逐点方向校正降低候选频宽误差，120 次选址与原峰谷校正一致。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-768
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 逐波矢校正与双换位决策
dataset_scope: 120 个开发起点，固定双换位，统一排除异向与双接触。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-768_202612210958
---

# 逐波矢校正与双换位决策

在 237 个单一同向接触候选上，频宽平均绝对误差从原峰谷校正的 20.91 降至逐点校正的 15.92。逐点线性与总量校正分别为 86.85 和 53.96。单位为归一化频率的百万分之一。

逐点方向和同系数原峰谷方向校正的平均遗憾均为 3.10，选择无分歧，主比较未通过。相对逐点线性有 19 胜 1 负，相对 761 排除双接触的方向法只改变一次选择。保留原峰谷方法作为低成本对照，765 的独立 MPB 和 762 的跨来源判断仍按原方案。

[逐例](../../../runs/20261221/EXP-INV-768_202612210958/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-768_202612210958/verified.sha256)

[方案](../../../experiments/research/EXP-INV-768-逐波矢校正与双换位决策.md) · [统计](../../../runs/20261221/EXP-INV-768_202612210958/metrics.json)
