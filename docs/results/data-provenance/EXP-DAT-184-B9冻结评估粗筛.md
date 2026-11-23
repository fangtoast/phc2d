---
title: EXP-DAT-184 B9冻结评估粗筛
summary: B9的0.82验证和测试各256个冻结候选中，分别1个和2个粗覆盖。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-184
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 512个预先冻结候选之81点十带MPB粗筛
dataset_scope: B9验证及测试侧独立周期场候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-184_202611231000
---

<!--
  Frozen B9 evaluation expansion coarse screening.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-184 B9冻结评估粗筛

验证和测试各256个母体在求解前冻结，按 B9 / 0.82 生成候选。母体和后代的1%周期对称近重复检查均无需隔离的匹配；439个后代与各自母体相似，保留其谱系。81点十带 MPB 中，验证侧 **1 / 256**、测试侧 **2 / 256** 个候选粗覆盖0.82；3个对象正在密集复核，可靠命中尚未确定。[母体检查](../../../runs/20261123/EXP-DAT-184_202611231000/parent_near_summary.json) · [后代检查](../../../runs/20261123/EXP-DAT-184_202611231000/child_near_summary.json) · [粗筛名单](../../../runs/20261123/EXP-DAT-184_202611231000/refine_inputs/manifest.json)

这反映本批候选和求解协议下的结果，不证明该频率不可实现，也不是条件生成器的命中率。目标根据 v49 开发和验证支持选择，既有测试覆盖此前已被查看；新冻结样本不用于训练或选参。[实验方案](../../../experiments/research/EXP-DAT-184-B9冻结评估频率扩充.md)
