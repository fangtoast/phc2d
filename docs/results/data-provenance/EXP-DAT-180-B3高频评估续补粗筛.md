---
title: EXP-DAT-180 B3高频评估续补粗筛
summary: B3的0.59验证和测试侧各256个冻结候选中，分别有3个和9个粗覆盖。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-180
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 512个预先冻结候选之81点十带MPB粗筛
dataset_scope: B3验证及测试侧独立周期场候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-180_202611230700
---

<!--
  Frozen B3 evaluation expansion coarse screening.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-180 B3高频评估续补粗筛

验证和测试各256个独立母体在求解前冻结，按 B3 / 0.59、目标宽度0.03生成候选；母体和后代均通过本批1%周期对称近重复检查。81点十带 MPB 中，验证侧 **3 / 256**、测试侧 **9 / 256** 个候选粗覆盖0.59；12个对象正在密集复核，最终可靠命中尚未确定。[母体检查](../../../runs/20261123/EXP-DAT-180_202611230700/parent_near_summary.json) · [后代检查](../../../runs/20261123/EXP-DAT-180_202611230700/child_near_summary.json) · [粗筛名单](../../../runs/20261123/EXP-DAT-180_202611230700/refine_inputs/manifest.json)

本批为独立冻结评估候选，不能视为条件生成器的命中率；前批使用不同母体和目标宽度，不能仅凭两批差异归因于参数变化。[前批复核](EXP-DAT-175-B3高频冻结粗筛.md) · [实验方案](../../../experiments/research/EXP-DAT-180-B3高频冻结评估续补.md)
