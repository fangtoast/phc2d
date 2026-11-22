---
title: EXP-DAT-181 多带对粗阴性抽查
summary: 两个目标各32个粗阴性密集复核均未发现可靠目标漏判。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-181
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 两个冻结查询并集各32个目标粗阴性的密集复核
dataset_scope: EXP-DAT-179独立开发候选抽样
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-181_202611230730
---

<!--
  Dense audit of coarse-negative active-selection candidates.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-181 多带对粗阴性抽查

从 EXP-DAT-179 冻结选样并集中的目标粗阴性均匀抽样，B7 / 0.59 从154个中取32个，B9 / 0.95 从166个中取32个。密集 MPB 复核后，B7有9个稳定开隙、B9有6个稳定开隙；**两组均没有可靠覆盖各自目标频率的结构**。[抽样与复核](../../../runs/20261123/EXP-DAT-181_202611230730/dense_comparison.json) · [实验方案](../../../experiments/research/EXP-DAT-181-多带对粗阴性密集抽查.md)

本次未发现的目标漏判不代表其余粗阴性均不存在漏判，也不证明在整个结构空间中的漏判率为零。对照组候选存在重叠；[EXP-DAT-179](EXP-DAT-179-多带对回灌前瞻粗筛.md) 既有可靠命中计数不因本次抽查而改变。15个稳定开隙结构可在来源核验和划分检查后用于补充数据，不能作为相应目标频率的正样本。
