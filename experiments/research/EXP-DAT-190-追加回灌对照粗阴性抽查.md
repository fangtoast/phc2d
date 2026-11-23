---
title: EXP-DAT-190 追加回灌对照粗阴性抽查
summary: 对追加回灌前瞻对照的粗阴性随机抽样密集复核。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-23
related_results: [EXP-DAT-185, EXP-DAT-189]
---

<!--
  Dense audit of coarse negatives in the incremental active-learning comparison.
  Author: fangtoast
  Email: fangtoast@foxmail.com
  Copyright (c) 2026 fangtoast. All rights reserved.
-->

# EXP-DAT-190 追加回灌对照粗阴性抽查

EXP-DAT-189 的可靠命中统计只密集复核了各自目标粗覆盖的候选。对 B7 / 0.59 和 B9 / 0.95 的冻结查询并集，分别从粗阴性中随机抽取32个，沿用相同密集波矢与分辨率协议，检查是否有可靠目标漏判。[前瞻结果](../../docs/results/data-provenance/EXP-DAT-189-追加回灌前瞻粗筛.md) · [配置](../../configs/research/exp_dat_190_multiband_coarse_negative_audit.yaml)

抽样在粗阳性密集复核结果已知之后提出，名单在本批密集求解前冻结。报告各目标抽样量、稳定开隙、可靠覆盖及原选样组；候选可被多组共享，不能将结果解释为独立组漏判率。未抽查的粗阴性仍未知。[此前抽查](../../docs/results/data-provenance/EXP-DAT-185-主动选样复验粗阴性抽查.md)

证据保存在 `runs/20261123/EXP-DAT-190_202611231600/`。
