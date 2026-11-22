---
title: EXP-DAT-163 B6B7历史库存续补
summary: 复用开发侧历史粗频谱补充B6与B7不同频率的候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-080, EXP-DAT-154, EXP-DAT-158, EXP-DAT-161, EXP-DAT-162]
---

# EXP-DAT-163 B6B7历史库存续补

当前每带对800个开发晶胞的全局唯一分配中，B6–B7、B7–B8分别缺91、13个。复用已有81点十带开发频谱，按配置中的多频率各选最多12个粗开隙候选，按目标裕量与掩膜哈希确定顺序，同一母系或掩膜只选一次。[当前配额](../../runs/20261122/EXP-DAT-158_202611221340/mixed_v35_validation.json) · [配置](../../configs/research/exp_dat_163_b6_b7_existing_coarse.yaml)

排除已入库及在途对象，核验原始频谱、来源池和哈希，检查候选与开发、冻结评估、并行候选的周期对称近重复；对通过者进行密集全布里渊区和分辨率复核，报告每组稳定开隙、可靠目标覆盖与不利结果；合并前重新检查划分隔离。

频率与上限是本批设置，不定义物理可行域或最终配额。利用历史粗标签筛选不能代表随机或生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-163_202611221431/`。

199个候选已核验原始频谱与来源哈希并通过近重复筛查，其中 B6 为130个、B7 为69个，密集复核后分别保留120个和46个稳定开隙。[来源证据](../../runs/20261122/EXP-DAT-163_202611221431/source_evidence.json) · [近重复筛查](../../runs/20261122/EXP-DAT-163_202611221431/near_summary.json)

[密集复核结果](../../docs/results/data-provenance/EXP-DAT-163-B6B7历史库存续补.md)
