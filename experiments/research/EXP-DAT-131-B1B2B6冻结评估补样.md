---
title: EXP-DAT-131 B1B2B6冻结评估补样
summary: 为B1、B2、B6补充预先分离的验证和测试结构。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-22
related_results: [EXP-DAT-124, EXP-DAT-130]
---

# EXP-DAT-131 B1B2B6冻结评估补样

当前最大流配额下 B1、B2、B6 的验证与测试侧均不足100个。预先冻结各768个验证和测试母体，每侧按256个分别设置 B1 / 0.29、B2 / 0.40、B6 / 0.67；母体、引导后代须排除既有、并行开发及冻结评估候选的近重复。[配置](../../configs/research/exp_dat_131_frozen_b1_b2_b6.yaml) · [当前配额](../../runs/20261122/EXP-DAT-124_202611220800/mixed_v14_final_quota_assignment.json)

用固定 PWE 参数生成后代并完成筛查，对通过者做81点十带 MPB；每个带对与划分按预定顺序最多选择64个粗开隙候选，密集复核全布里渊区和分辨率，记录全部组别的稳定开隙及目标频率覆盖。测试侧保持冻结；未来开发批次必须排除所有本批母体与后代。引导和预筛选会改变分布，该结果不是随机几何或生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-131_202611220910/`。

330个候选经密集复核确认245个保持开隙，跨划分检查通过，混合集正在构建。[复核结果](../../docs/results/data-provenance/EXP-DAT-131-冻结评估粗筛.md) · [划分检查](../../runs/20261122/EXP-DAT-131_202611220910/evaluation_split_validation.json)
