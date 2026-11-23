---
title: EXP-DAT-176 B7B9稀缺频率粗筛
summary: 512个独立候选中，B7和B9分别确认24个和1个可靠目标覆盖。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-176
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 512个预冻结独立候选的81点十带MPB粗筛与46个目标粗覆盖候选密集复核
dataset_scope: B7与B9开发侧独立周期场候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-176_202611230440
---

<!--
  Coarse screening of sparse-frequency development candidates.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-176 B7B9稀缺频率粗筛

512个独立周期场母体经固定 PWE 引导生成二值候选，分别针对 B7 / 0.59、B9 / 0.95 各256个。母体和后代与其他参考结构的1%周期对称查重未发现需隔离的匹配；其中174个后代与各自母体在该阈值内相似。[母体查重](../../../runs/20261123/EXP-DAT-176_202611230440/parent_near_summary.json) · [后代查重](../../../runs/20261123/EXP-DAT-176_202611230440/child_near_summary.json)

81点十带 MPB 中，B7 / 0.59 有44 / 256个粗覆盖，密集复核后37个稳定开隙，**24个可靠覆盖0.59**；B9 / 0.95 有2 / 256个粗覆盖，复核后**1个可靠覆盖0.95**。[逐候选粗算](../../../runs/20261123/EXP-DAT-176_202611230440/coarse_summary.json) · [密集复核](../../../runs/20261123/EXP-DAT-176_202611230440/dense_comparison.json) · [实验方案](../../../experiments/research/EXP-DAT-176-B7B9稀缺频率独立扩充.md)

B7的256个候选均未与各自母体达到1%相似阈值；B9有174个达到该阈值，两个 B9 粗覆盖都在这174个中。这个观察表明本批 B9 硬掩膜变化常较小，但不能据此判定 PWE 引导是否造成目标覆盖。[按母体相似性统计](../../../runs/20261123/EXP-DAT-176_202611230440/parent_similarity_coarse_summary.json)
