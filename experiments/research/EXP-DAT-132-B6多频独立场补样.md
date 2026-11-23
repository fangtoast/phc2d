---
title: EXP-DAT-132 B6多频独立场补样
summary: 为B6–B7开发集增加四个频率区域的独立周期场候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-122, EXP-DAT-130, EXP-DAT-131]
---

# EXP-DAT-132 B6多频独立场补样

B6–B7 开发侧距均衡配额仍有缺口，且频率覆盖不均。本实验生成512个独立周期场母体，0.62、0.65、0.67、0.70各分配128个并经固定 PWE 引导。频率是本批探索位置，不代表可行域边界。[配置](../../configs/research/exp_dat_132_b6_frequency_fields.yaml) · [现有配额](../../runs/20261122/EXP-DAT-124_202611220800/mixed_v15_final_quota_assignment.json)

母体与后代必须筛查历史开发、在算候选和冻结评估结构，包括 EXP-DAT-131 全部母体与后代；对通过筛查者做81点十带 MPB，再对 B6 粗开隙候选做密集全布里渊区与分辨率复核。分频率报告候选、粗开隙、粗覆盖、稳定开隙及可靠目标覆盖，合并前检查来源和划分。引导候选的命中率不代表生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-132_202611220920/`。

四组115个粗开隙候选经密集复核，68个保持开隙，开发集合并审计通过。[复核结果](../../docs/results/data-provenance/EXP-DAT-132-B6多频独立场粗筛.md) · [合并审计](../../runs/20261122/EXP-DAT-132_202611220920/overlay_validation.json)
