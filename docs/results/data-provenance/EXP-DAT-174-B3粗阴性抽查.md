---
title: EXP-DAT-174 B3粗阴性抽查
summary: 从244个查询并集粗阴性中随机抽查32个，未发现两个目标频率的可靠命中。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-174
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 前瞻查询并集中32个均匀随机粗阴性候选的密集MPB复核
dataset_scope: EXP-DAT-171开发候选并集
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-174_202611230700
---

<!--
  Dense replay of a random sample of coarse negatives.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-174 B3粗阴性抽查

从 EXP-DAT-171 的244个两个目标均未粗覆盖的查询并集候选中，预先均匀随机抽取32个进行密集波矢与分辨率复核。1个保持稳定正带隙，**0个可靠覆盖0.57，0个可靠覆盖0.59**；因此本次抽查没有增加各策略已确认的目标命中数。[冻结抽样](../../../runs/20261123/EXP-DAT-174_202611230700/refine_inputs/manifest.json) · [密集复核](../../../runs/20261123/EXP-DAT-174_202611230700/dense_comparison.json) · [选样对照](EXP-DAT-171-B3回灌多种子前瞻粗筛.md)

该抽样针对预选查询并集的粗阴性，不能推断整个候选池或各策略的独立漏判率；其余212个粗阴性没有密集复核。[实验方案](../../../experiments/research/EXP-DAT-174-B3粗阴性密集抽查.md)
