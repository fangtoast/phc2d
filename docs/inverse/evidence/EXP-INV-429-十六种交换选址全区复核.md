---
title: EXP-INV-429 十六种交换选址全区复核
summary: 十六组合投影优于小候选池的宽度信号未转化为安全正宽优势
page_type: evidence
status: draft
audience: 光子晶体研究者
owner: 逆向设计研究者
last_reviewed: 2026-12-20
reading_time: 1 minute
primary_layer: L3
experiment_id: EXP-INV-429
evidence_level: solver_replay
evidence_date: 2026-12-20
evidence_scope: 十六种交换选址全区复核
dataset_scope: 48 个起点、125 个不同结构，全区 MPB
author: fangtoast
validation_backend: mixed
evidence_status: pilot
planning_ref: docs/inverse/planning/带隙几何规律.md
planning_sync: completed
source_artifacts:
  - runs/20261220/EXP-INV-429_202612201115
---

# 十六种交换选址全区复核

四项主比较结构在 45/48 个起点共同通过数值检查。十六组合投影相对原样、四组合投影、十六组合逐点相加的平均宽度增量依次为 952、681、6 个百万分之一。最后一项区间为 [0, 23.48]，仅三例改善，无一超过双方误差预算合计。

按各法有效样本计，原样安全正宽 42/48，十六组合投影 40/45。缺失三例，不能将计数差视为确认损失。联合判据未通过。扩大候选池比改变评分方式更值得复核。

[逐例](../../../runs/20261220/EXP-INV-429_202612201115/design.csv) · [校验](../../../runs/20261220/EXP-INV-429_202612201115/design.sha256)

[方案](../../../experiments/research/EXP-INV-429-十六种交换选址全区复核.md) · [统计](../../../runs/20261220/EXP-INV-429_202612201115/metrics.json)
