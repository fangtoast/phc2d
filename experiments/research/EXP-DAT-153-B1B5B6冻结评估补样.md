---
title: EXP-DAT-153 B1B5B6冻结评估补样
summary: 为B1、B5与B6补充预先隔离的验证和测试候选。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-131, EXP-DAT-140, EXP-DAT-143, EXP-DAT-152]
---

# EXP-DAT-153 B1B5B6冻结评估补样

当前唯一晶胞配额中，B1 验证与测试分别缺23、41个；B5 验证缺12个，B6 验证与测试分别缺13、7个。预先冻结验证和测试各512个新母体，每侧对 B1 / 0.29、B1 / 0.31、B5 / 0.64、B6 / 0.67各分配128个；频率是本批探索位置，不定义物理可行域。[当前配额](../../runs/20261122/EXP-DAT-147_202611221150/mixed_v28_validation.json) · [配置](../../configs/research/exp_dat_153_frozen_b1_b5_b6.yaml)

对固定参数引导的母体与后代筛查历史、并行开发和全部冻结评估参考的周期对称近重复；对保留候选做81点十带 MPB，每个带对、频率与划分按预定顺序最多选64个粗开隙候选进行密集全布里渊区及分辨率复核。后续开发批次须排除本批全部冻结母体与后代；合并前核验结构、母系和划分。记录可靠目标覆盖以及未覆盖和未通过数值门的结果。

固定引导和预筛选结果不代表随机结构或生成器筛选前命中率。评估侧独立性和频率覆盖仍须以实际审计验证。证据保存于 `runs/20261122/EXP-DAT-153_202611221250/`。

1024个候选完成粗算，192个粗开隙候选密集复核后111个保持开隙，并完成当时的精确划分隔离核验。[复核结果](../../docs/results/data-provenance/EXP-DAT-153-B1B5B6冻结评估粗筛.md)
