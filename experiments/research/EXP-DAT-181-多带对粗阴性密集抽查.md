---
title: EXP-DAT-181 多带对粗阴性密集抽查
summary: 对独立前瞻查询并集中的两个目标粗阴性各随机抽取32个密集复核。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-174, EXP-DAT-179]
---

<!--
  Coarse-negative audit for the independent multiband acquisition comparison.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-181 多带对粗阴性密集抽查

EXP-DAT-179 仅对各自目标粗覆盖者密集复核，粗阴性可能存在可靠目标命中。分别从 B7 / 0.59 和 B9 / 0.95 的冻结查询并集中，均匀随机抽取32个粗阴性，沿用相同密集波矢和分辨率协议。抽样名单与种子在本次密集结果产生前固定。[前瞻对照](EXP-DAT-179-多带对回灌独立前瞻.md) · [配置](../../configs/research/exp_dat_181_multiband_coarse_negative_audit.yaml)

分别报告粗阴性抽样量、稳定开隙、可靠目标覆盖及其对应原选样组。若发生漏判，将已确认命中增加到对应组的补充结果；未抽查粗阴性仍未知。两种子模型共用候选池，不能把抽样结果作为各组独立漏判率或整个结构空间的无偏估计。

证据保存在 `runs/20261123/EXP-DAT-181_202611230730/`。

密集复核已完成，两组各32个抽查对象均未发现可靠目标漏判。[结果](../../docs/results/data-provenance/EXP-DAT-181-多带对粗阴性抽查.md)
