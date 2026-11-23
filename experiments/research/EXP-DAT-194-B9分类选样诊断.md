---
title: EXP-DAT-194 B9分类选样诊断
summary: 比较开隙分类与目标频率分类在既有独立候选池上的事后诊断。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-188, EXP-DAT-189]
---

<!--
  B9 classifier diagnostic following weak edge-regression ranking.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-194 B9分类选样诊断

EXP-DAT-189 的 B9 候选上，既有带边模型对粗开隙排序较弱。本实验在 [EXP-DAT-188](EXP-DAT-188-主动选样追加标签回灌.md) 相同开发数据上，分别训练 B9 粗开隙分类器和 B9 / 0.95 粗目标覆盖分类器，各用三个种子和三成员集成，探索是否改善候选排序。[配置](../../configs/research/exp_dat_194_b9_classifier_diagnostic.yaml) · [排序诊断](../../docs/results/data-provenance/EXP-DAT-189-追加回灌前瞻粗筛.md)

保留全部已有开发正负标签和原开发留出划分，不使用 EXP-DAT-189、192、193 评估候选的标签训练。记录训练集及权重哈希、正负样本数、训练耗时、留出集结果。在 EXP-DAT-189 的 B9 候选上，仅以已有81点标签比较粗开隙排序 AUC 和目标频率排序；0.95 粗覆盖仅2例，指标不稳定。使用相同的64次查询预算及既有共享随机组作探索性比较，并完整报告查询重叠及未密集复核部分。

此诊断是在 EXP-DAT-189 结果已知后提出，并非独立前瞻测试，不代表生成器筛选前命中率。即使事后表现较好，也须在新候选池事先冻结模型及选样，再与等预算随机组进行真实 MPB 和密集复核。运行证据保存在 `runs/20261123/EXP-DAT-194_202611232000/`。

两种分类器的粗开隙排序均未超过既有带边回归模型；0.95的粗覆盖候选经前项密集复核均未保留稳定带隙。[诊断结果](../../docs/results/data-provenance/EXP-DAT-194-B9分类选样诊断.md)
