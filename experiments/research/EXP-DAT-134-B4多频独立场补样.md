---
title: EXP-DAT-134 B4多频独立场补样
summary: 为B4–B5开发集增加四个频率区域的独立周期场候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-117, EXP-DAT-130, EXP-DAT-133]
---

# EXP-DAT-134 B4多频独立场补样

B4–B5 开发侧距均衡配额仍有缺口。生成512个独立周期场母体，在0.53、0.57、0.61、0.65各分配128个，使用固定 PWE 参数引导；频率为本批探索位置，不代表可行域边界。[配置](../../configs/research/exp_dat_134_b4_frequency_fields.yaml) · [当前配额](../../runs/20261122/EXP-DAT-124_202611220800/mixed_v15_final_quota_assignment.json)

母体和后代按约定阈值筛查历史、并行和冻结评估结构，包含 EXP-DAT-131 所有母体与后代及 EXP-DAT-133 并行候选；对通过筛查者做81点十带 MPB，对 B4 粗开隙者做密集全布里渊区及分辨率复核。按频率保留粗开隙、粗覆盖、稳定开隙、可靠目标覆盖、来源及求解证据，合入前验证划分。固定引导候选的命中率不是生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-134_202611220940/`。

四组候选共291个粗开隙，密集复核后223个保持开隙。[筛选结果](../../docs/results/data-provenance/EXP-DAT-134-B4多频独立场粗筛.md)
