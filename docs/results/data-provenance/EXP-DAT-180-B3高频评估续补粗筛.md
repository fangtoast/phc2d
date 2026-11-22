---
title: EXP-DAT-180 B3高频评估续补粗筛
summary: B3的0.59独立冻结候选密集复核后验证侧0个、测试侧1个可靠覆盖。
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
evidence_scope: 512个冻结候选的81点粗筛与12个粗覆盖对象的密集复核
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

验证和测试各256个独立母体在求解前冻结，按 B3 / 0.59、目标宽度0.03生成候选；母体和后代均通过本批1%周期对称近重复检查。81点十带 MPB 中，验证侧 **3 / 256**、测试侧 **9 / 256** 个候选粗覆盖0.59；12个粗覆盖对象全部完成密集复核：验证侧2个稳定开隙、其中0个可靠覆盖0.59；测试侧7个稳定开隙、其中1个可靠覆盖0.59。[母体检查](../../../runs/20261123/EXP-DAT-180_202611230700/parent_near_summary.json) · [后代检查](../../../runs/20261123/EXP-DAT-180_202611230700/child_near_summary.json) · [粗筛名单](../../../runs/20261123/EXP-DAT-180_202611230700/refine_inputs/manifest.json) · [密集复核](../../../runs/20261123/EXP-DAT-180_202611230700/dense_comparison.json)

本批为独立冻结评估候选，不能视为条件生成器的命中率；前批使用不同母体和目标宽度，不能仅凭两批差异归因于参数变化。[前批复核](EXP-DAT-175-B3高频冻结粗筛.md) · [实验方案](../../../experiments/research/EXP-DAT-180-B3高频冻结评估续补.md)

复核仅覆盖粗筛认定的目标覆盖对象，未对其余粗阴性逐一密集复核；该测试样本尚待合并及跨划分近重复检查。
