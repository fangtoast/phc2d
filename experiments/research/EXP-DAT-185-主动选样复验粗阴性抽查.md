---
title: EXP-DAT-185 主动选样复验粗阴性抽查
summary: 对第二批独立前瞻对照的粗阴性抽样进行密集复核。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-181, EXP-DAT-183]
---

<!--
  Dense audit of coarse negatives in independent active selection replication.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-185 主动选样复验粗阴性抽查

EXP-DAT-183 仅对各自目标粗覆盖者密集复核，可靠目标命中可能漏掉粗阴性。按 EXP-DAT-181 的同类方法，从 B7 / 0.59 和 B9 / 0.95 的冻结查询并集各均匀随机抽取32个粗阴性，沿用相同密集波矢与分辨率协议。[复验结果](../../docs/results/data-provenance/EXP-DAT-183-多带对主动选样复验.md) · [配置](../../configs/research/exp_dat_185_multiband_coarse_negative_audit.yaml)

本批抽样是在粗阳性密集复核结果已知后提出，抽样名单在本批粗阴性密集求解前固定。分别报告抽样量、稳定开隙、可靠目标覆盖及对应原选样组；未抽查粗阴性仍未知。组间候选有重叠，不把抽样结果称为各组独立漏判率或全空间估计。

证据保存在 `runs/20261123/EXP-DAT-185_202611231100/`。

两个目标各32个粗阴性均完成密集复核，均未发现可靠目标漏判。[抽查结果](../../docs/results/data-provenance/EXP-DAT-185-主动选样复验粗阴性抽查.md)
