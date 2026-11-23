---
title: EXP-DAT-183 多带对主动选样独立复验
summary: 用新的独立候选池复验主动选样与随机选样的同预算目标命中。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-178, EXP-DAT-179, EXP-DAT-181]
---

<!--
  Independent replication of multiband active selection.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-183 多带对主动选样独立复验

EXP-DAT-179 在一个独立候选池中观察到回灌模型对 B7 / 0.59 的已确认命中多于共享随机组，但 B9 / 0.95 未确认命中。本实验用新随机种子生成独立开发母体，针对两个目标各生成256个候选，并在物理计算前检查与既有数据和 EXP-DAT-182 冻结评估候选的1%周期对称近重复。[已有对照](../../docs/results/data-provenance/EXP-DAT-179-多带对回灌前瞻粗筛.md) · [配置](../../configs/research/exp_dat_183_multiband_active_replication.yaml)

沿用 EXP-DAT-178 的回灌前后三个匹配模型种子及共享随机组，每组各选64个；选样及模型身份在任何 MPB 计算前冻结。之后统一计算全部候选的81点十带 MPB，并对各目标粗覆盖者做密集复核。报告各组粗覆盖、可靠目标命中及重叠；未抽查粗阴性时可靠命中为下限。同一候选池上的三个模型种子不是独立物理实验，也不代表生成器筛选前命中率。

结果保存在 `runs/20261123/EXP-DAT-183_202611230900/`。

密集复核后，B7回灌模型三种子已确认19、21、16 / 64，随机6 / 64；B9各组均无已确认可靠命中。粗阴性未全部复核。[复验结果](../../docs/results/data-provenance/EXP-DAT-183-多带对主动选样复验.md)
