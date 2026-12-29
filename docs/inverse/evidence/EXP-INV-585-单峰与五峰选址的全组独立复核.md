---
title: EXP-INV-585 单峰与五峰选址的全组独立复核
summary: 开发组 93 个共同有效起点上，五峰比单峰新增三个保守开隙，平均有符号带宽提高 0.000526。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-585
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 单峰与五峰选址的全组独立复核
dataset_scope: 97 个开发起点，原样、单峰和五峰共 235 个不同结构，B3–B4 TE 1/8.9
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-585_202612202305
---

# 单峰与五峰选址的全组独立复核

开发组通过预设的独立 MPB 复核。97 组中原样、单峰、五峰分别有 2、1、3 项未过数值门。93 个共同有效起点中，单峰保守开隙 21 个，五峰 24 个，新增 71659、89967、55169 三例，没有丢失。五峰减单峰的平均有符号带宽为 0.000526，配对 95% 区间为 [0.000346, 0.000727]。

89967 的原样、单峰和五峰宽度约为 −0.002693、−0.001305、+0.002190。55169 的单峰为微小正宽，未超过误差门。48427 的五峰终点在 FEM 为正宽，MPB 为负，需核对第三带竞争峰位置。下一步由 593 检查预留起点迁移。

[逐例](../../../runs/20261220/EXP-INV-585_202612202305/design.csv) · [核验](../../../runs/20261220/EXP-INV-585_202612202305/design.sha256)

[方案](../../../experiments/research/EXP-INV-585-单峰与五峰选址的全组独立复核.md) · [统计](../../../runs/20261220/EXP-INV-585_202612202305/metrics.json)
