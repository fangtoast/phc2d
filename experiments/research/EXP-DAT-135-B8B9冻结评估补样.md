---
title: EXP-DAT-135 B8B9冻结评估补样
summary: 为B8、B9补充预先分离的验证和测试候选。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-124, EXP-DAT-131, EXP-DAT-134]
---

# EXP-DAT-135 B8B9冻结评估补样

当前最大流配额下 B8、B9 的验证与测试侧仍不足100个。预先冻结验证和测试各512个新母体，每侧按256个分别设置 B8 / 0.80 与 B9 / 0.86，后者补充此前 B9 / 0.82 的探索频率。对母体和引导后代筛查历史、并行开发以及所有冻结评估结构的近重复。[配置](../../configs/research/exp_dat_135_frozen_b8_b9.yaml) · [当前配额](../../runs/20261122/EXP-DAT-129_202611220850/mixed_v16_final_quota_assignment.json)

用固定 PWE 参数生成后代并完成筛查，对通过者做81点十带 MPB；每个带对与划分按预定顺序最多选择64个粗开隙候选，密集复核全布里渊区和分辨率，记录稳定开隙及目标频率覆盖。测试侧保持冻结；后续开发批次必须排除本批所有母体与后代。固定引导和预筛选会改变分布，该结果不是生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-135_202611220950/`。

237个候选完成密集复核，111个保持开隙。[筛选结果](../../docs/results/data-provenance/EXP-DAT-135-B8B9冻结评估粗筛.md)
