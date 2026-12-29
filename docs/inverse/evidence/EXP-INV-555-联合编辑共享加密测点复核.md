---
title: EXP-INV-555 联合编辑共享加密测点复核
summary: 共享加密位置后，四分支均出现以第三带峰为主的频移非加性。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-555
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 联合编辑共享加密测点复核
dataset_scope: 552 四个分支各 32 个终点，共补算 4985 个结构波矢组合
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-555_202612202106
---

# 联合编辑共享加密测点复核

各分支采用同一组加密位置后，五轮联合编辑的实际带宽仍高于按单轮频移叠加再取极值得到的预测。下表单位为归一化频率的百万分之一。

| 分支 | 共同位置数 | 实算减叠加 | 其中第三带峰贡献 | 极值重选项 | 开隙符号误判 |
|---|---:|---:|---:|---:|---:|
| 36833 形状 | 349 | 2118 | 1771 | −853 | 0/32 |
| 36833 完整 | 365 | 1990 | 1701 | −481 | 0/32 |
| 59410 形状 | 376 | 1294 | 1051 | −847 | 8/32 |
| 59410 交互 | 349 | 1284 | 1297 | −188 | 4/32 |

四个分支都通过本次非加性与第三带贡献判据。固定在实算第三带最高点，差值与表中峰贡献一致。说明即使直接给定峰的位置，逐轮相加仍低估了压低第三带峰的效果。共享集合来自既有加密位置，可能遗漏中间区域，仍需新测点与独立求解器检查。

[逐例](../../../runs/20261220/EXP-INV-555_202612202106/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-555_202612202106/verified.sha256)

[方案](../../../experiments/research/EXP-INV-555-联合编辑共享加密测点复核.md) · [统计](../../../runs/20261220/EXP-INV-555_202612202106/metrics.json)
