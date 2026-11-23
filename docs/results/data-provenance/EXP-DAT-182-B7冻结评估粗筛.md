---
title: EXP-DAT-182 B7冻结评估粗筛
summary: B7的0.59冻结候选密集复核后，验证和测试各确认17个可靠目标覆盖。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-182
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 512个冻结候选81点粗筛及64个粗覆盖对象密集复核
dataset_scope: B7验证及测试侧独立周期场候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-182_202611230800
---

<!--
  Frozen B7 evaluation expansion coarse screening.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-182 B7冻结评估粗筛

验证和测试各256个独立母体在求解前冻结，按 B7 / 0.59 生成候选。母体和后代的1%周期对称近重复检查均无需隔离的匹配；1个后代与其自身母体相似，谱系被保留。81点十带 MPB 中，验证侧 **38 / 256**、测试侧 **46 / 256** 个候选粗覆盖0.59；按预设上限各选32个进行密集复核：验证侧26个稳定开隙、其中17个可靠覆盖0.59；测试侧28个稳定开隙、其中17个可靠覆盖0.59。[母体检查](../../../runs/20261123/EXP-DAT-182_202611230800/parent_near_summary.json) · [后代检查](../../../runs/20261123/EXP-DAT-182_202611230800/child_near_summary.json) · [粗筛名单](../../../runs/20261123/EXP-DAT-182_202611230800/refine_inputs/manifest.json) · [密集复核](../../../runs/20261123/EXP-DAT-182_202611230800/dense_comparison.json)

这批冻结评估候选不用于训练或选参；粗筛覆盖数不是密集复核通过数，也不是条件生成器命中率。[实验方案](../../../experiments/research/EXP-DAT-182-B7目标频率冻结评估扩充.md)

本批仍有6个验证和14个测试侧粗覆盖候选未被选入密集复核，粗阴性也未全部密集复核；新样本尚待合并与跨划分检查。
