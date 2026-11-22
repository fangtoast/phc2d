---
title: EXP-DAT-140 B4B5冻结评估补样
summary: 为B4、B5补充预先分离的验证和测试候选。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-131, EXP-DAT-134, EXP-DAT-135, EXP-DAT-139]
---

# EXP-DAT-140 B4B5冻结评估补样

当前最大流配额下 B4–B5 和 B5–B6 的验证与测试侧不足100个。预先冻结验证和测试各512个新母体，每侧按256个分别设置 B4 / 0.57 与 B5 / 0.64；这两个频率在当前开发集有样本覆盖，属于本批探索条件，不定义物理可行域。[配置](../../configs/research/exp_dat_140_frozen_b4_b5.yaml) · [当前配额](../../runs/20261122/EXP-DAT-134_202611220940/mixed_v19_final_quota_assignment.json)

用固定 PWE 参数生成后代，对母体与后代筛查历史、并行开发以及全部冻结评估候选的近重复；对通过者做81点十带 MPB，每个带对与划分按预定顺序最多选择64个粗开隙候选，密集复核全布里渊区和分辨率。后续开发批次须排除本批全部母体与后代；固定引导和预筛选的结果不代表生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-140_202611221040/`。

220个候选完成密集复核，158个保持开隙。[筛选结果](../../docs/results/data-provenance/EXP-DAT-140-B4B5冻结评估粗筛.md)
