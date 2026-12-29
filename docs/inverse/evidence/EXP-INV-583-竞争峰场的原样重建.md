---
title: EXP-INV-583 竞争峰场的原样重建
summary: 97 个起点的原峰谷场和频率完全复现，首个竞争位置与原峰的频差中位数为 0.001619。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-583
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 竞争峰场的原样重建
dataset_scope: 582 同批起点，128 FEM 场与 192 FEM 频差
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-583_202612202301
---

# 竞争峰场的原样重建

四个竞争点相对原峰的落后量中位数依次为 0.001619、0.004635、0.006642、0.009493。第一竞争点在两个原样上已高于原峰。与 578 对照，原峰谷点频率和场的最大绝对差均为零，六点场能量归一化偏差小于 2×10⁻¹³。

584 保留全部 97 个起点。只用原样的场和频差判断修改位置，重新搜索终点后评价带宽。

[频差](../../../runs/20261220/EXP-INV-583_202612202301/contrast.csv) · [核验](../../../runs/20261220/EXP-INV-583_202612202301/verified.sha256)

[方案](../../../experiments/research/EXP-INV-583-竞争峰场的原样重建.md) · [统计](../../../runs/20261220/EXP-INV-583_202612202301/metrics.json)
