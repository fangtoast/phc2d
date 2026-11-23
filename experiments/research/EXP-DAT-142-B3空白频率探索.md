---
title: EXP-DAT-142 B3空白频率探索
summary: 在B3–B4开发集覆盖空白附近探索独立周期场候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-130, EXP-DAT-138, EXP-DAT-141]
---

# EXP-DAT-142 B3空白频率探索

目前 B3–B4 的开发样本在约0.551–0.600之间无认证覆盖，这只描述已搜索数据。生成512个独立周期场母体，在0.55、0.57、0.59、0.61各分配128个，使用固定 PWE 参数引导；保留所有粗筛和密集复核结果，不将未命中解释为物理不可行。[配置](../../configs/research/exp_dat_142_b3_gap_frequency_fields.yaml) · [现有频率画像](../../runs/20261122/EXP-DAT-138_202611221020/development_frequency_profile.json)

母体和后代按约定阈值筛查历史、并行及冻结评估结构，包括 EXP-DAT-141 全部母体和后代；对通过筛查者做81点十带 MPB，对 B3 粗开隙者做密集全布里渊区和分辨率复核。按频率报告粗开隙、粗覆盖、稳定开隙及可靠目标覆盖，保留来源及逐候选证据，合并前核对划分。固定引导候选的结果不代表生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-142_202611221100/`。

512个候选粗筛得到116个B3粗开隙，密集复核后41个保持开隙；0.57和0.59引导组分别确认2个和1个目标命中。[筛选结果](../../docs/results/data-provenance/EXP-DAT-142-B3空白频率粗筛.md)
