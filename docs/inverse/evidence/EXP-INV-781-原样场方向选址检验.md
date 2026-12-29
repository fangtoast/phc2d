---
title: EXP-INV-781 原样场方向选址检验
summary: 仅用原样场时方向修正提高平均带宽与调频精度，未改善指定频率覆盖。
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-21
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-781
evidence_level: solver_replay
evidence_date: 2026-12-21
evidence_scope: 原样场方向选址检验
dataset_scope: 384 个已见 B3–B4 TE 起点，十点选址、365 点复核。
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261221/EXP-INV-781_202612211048
---

# 原样场方向选址检验

方向项相对无共边、总量、共享系数三种对照，扩隙与调频六项通过。与共享系数相比，平均相对带宽增加 0.003965 个百分点，265 个共同开隙起点的平均中心误差减少 0.00001567。四种方法均开隙 265 个、调频达标 27 个。覆盖由各对照的 164 个降至 163 个，覆盖三项均未通过。

结果支持在这批结构上利用原样场方向微调选址。787 检查覆盖失败的来源，783 检验新噪声迁移。

[逐例](../../../runs/20261221/EXP-INV-781_202612211048/contrast.csv) · [核验](../../../runs/20261221/EXP-INV-781_202612211048/verified.sha256)

[方案](../../../experiments/research/EXP-INV-781-原样场方向选址检验.md) · [统计](../../../runs/20261221/EXP-INV-781_202612211048/metrics.json)
