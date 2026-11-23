---
title: EXP-DAT-143 B1B9冻结评估补样
summary: 为B1、B9补充预先分离的验证和测试候选。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-131, EXP-DAT-135, EXP-DAT-139, EXP-DAT-142]
---

# EXP-DAT-143 B1B9冻结评估补样

当前最大流配额下 B1–B2 和 B9–B10 的验证与测试侧不足100个。预先冻结验证和测试各512个新母体，每侧按256个分别设置 B1 / 0.29 与 B9 / 0.94；后者补充此前0.82和0.86附近的探索条件，不定义物理可行域。[配置](../../configs/research/exp_dat_143_frozen_b1_b9.yaml) · [当前配额](../../runs/20261122/EXP-DAT-139_202611221030/mixed_v21_final_quota_assignment.json)

用固定 PWE 参数生成后代，对母体与后代筛查历史、并行开发以及全部冻结评估候选的近重复；对通过者做81点十带 MPB，每个带对与划分按预定顺序最多选择64个粗开隙候选，密集复核全布里渊区和分辨率。后续开发批次须排除本批全部母体与后代；固定引导和预筛选的结果不代表生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-143_202611221110/`。

200个候选完成密集复核，76个保持开隙。[筛选结果](../../docs/results/data-provenance/EXP-DAT-143-B1B9冻结评估粗筛.md)
