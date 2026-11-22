---
title: EXP-DAT-144 B8多频独立场补样
summary: 为B8–B9开发集增加四个频率区域的独立周期场候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-133, EXP-DAT-135, EXP-DAT-143]
---

# EXP-DAT-144 B8多频独立场补样

B8–B9 开发侧距均衡配额仍有缺口。生成512个独立周期场母体，在0.74、0.78、0.80、0.84各分配128个，使用固定 PWE 参数引导；频率为本批探索位置，不定义可行域边界。[配置](../../configs/research/exp_dat_144_b8_frequency_fields.yaml) · [当前配额](../../runs/20261122/EXP-DAT-139_202611221030/mixed_v21_final_quota_assignment.json)

母体和后代按约定阈值筛查历史、并行及冻结评估结构，包括 EXP-DAT-143 全部冻结母体与后代；对通过筛查者做81点十带 MPB，对 B8 粗开隙者做密集全布里渊区和分辨率复核。按频率报告粗开隙、粗覆盖、稳定开隙和可靠目标覆盖，保留来源及逐候选证据，合并前核对划分。固定引导候选的结果不代表生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-144_202611221120/`。

512个候选经粗筛得到148个B8粗开隙，密集复核后83个保持开隙。[筛选结果](../../docs/results/data-provenance/EXP-DAT-144-B8多频独立场粗筛.md)
