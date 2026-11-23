---
title: EXP-DAT-130 B3多频独立场补样
summary: 为B3–B4开发集增加四个频率区域的独立周期场候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-123, EXP-DAT-125, EXP-DAT-129]
---

# EXP-DAT-130 B3多频独立场补样

B3–B4 开发侧有效结构仍不足均衡配额。生成512个独立周期场母体，按 0.44、0.46、0.48、0.50 各分配128个，通过固定 PWE 引导得到后代；频率为本批探索位置，不视作模型连续调频范围的边界。[配置](../../configs/research/exp_dat_130_b3_frequency_fields.yaml)

母体和后代均按约定阈值筛查历史开发、在算及冻结评估结构，筛查范围包含并行 EXP-DAT-128 和 EXP-DAT-129。对通过筛查者做81点十带 MPB，对 B3 粗开隙者做密集全布里渊区及分辨率复核，保留逐候选来源、校验和与全部正负结果。按频率分别报告候选数、粗开隙、粗覆盖、稳定开隙与可靠覆盖；合入开发集前再次核对身份和母系。固定引导后的命中率不代表生成器筛选前命中率。

运行证据保存在 `runs/20261122/EXP-DAT-130_202611220900/`。

四组277个粗开隙候选经密集复核，211个保持开隙，已完成开发集合并审计。[复核结果](../../docs/results/data-provenance/EXP-DAT-130-B3多频独立场粗筛.md) · [合并审计](../../runs/20261122/EXP-DAT-130_202611220900/overlay_validation.json)
