---
title: EXP-INV-593 预留组四种选址的独立物理复核
summary: 预留组 MPB 共同有效 74 例，单峰保守新开隙 18 个，双峰与五峰各 24 个，未确认五峰优于双峰。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-593
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 预留组四种选址的独立物理复核
dataset_scope: 75 个预留起点、原样及四种终点，去重后 279 个结构，B3–B4 TE 1/8.9
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-593_202612202336
---

# 预留组四种选址的独立物理复核

仅五峰平均方案有一例未过数值门。74 个共同有效起点中，单峰、五峰平均、双峰最小和五峰最小的保守新开隙分别为 18、21、24、24。五峰最小相对单峰新增 7 例，丢失 208497 一例。该例五峰名义宽度 0.000243，低于误差阈值 0.000306。

五峰最小相对前三者的平均有符号宽度差和配对 98.33% 区间为 782 [472,1128]、545 [376,714]、25 [−15,72]，单位为归一化频率百万分之一。相对单峰和平均的优势在 MPB 得到支持，整组判据因双峰对照未通过。已知 FEM 结果，属于求解器复核。597 回代共同坐标检查漏峰。

[逐例](../../../runs/20261220/EXP-INV-593_202612202336/design.csv) · [核验](../../../runs/20261220/EXP-INV-593_202612202336/design.sha256)

[方案](../../../experiments/research/EXP-INV-593-预留组四种选址的独立物理复核.md) · [统计](../../../runs/20261220/EXP-INV-593_202612202336/metrics.json)
