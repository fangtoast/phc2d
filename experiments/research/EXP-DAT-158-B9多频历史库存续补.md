---
title: EXP-DAT-158 B9多频历史库存续补
summary: 复用开发侧历史粗频谱补充B9多个频率的候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-129, EXP-DAT-154, EXP-DAT-155, EXP-DAT-156, EXP-DAT-157]
---

# EXP-DAT-158 B9多频历史库存续补

B9–B10 在每带对800个开发晶胞的当前唯一分配中缺177个。复用既有81点十带开发频谱，按配置的0.78至0.96十个预选频率分别选最多16个粗开隙候选，按目标裕量和掩膜哈希确定顺序，同一母系或掩膜只选一次。[当前分配](../../runs/20261122/EXP-DAT-154_202611221300/mixed_v32_validation.json) · [配置](../../configs/research/exp_dat_158_b9_existing_coarse.yaml)

筛除现有数据与并行批次，检查候选与开发、冻结评估和并行候选的周期对称近重复；对通过者做密集全布里渊区及空间分辨率复核。保留源池、频谱、选样、近重复结果与逐晶胞证据，报告不同频率的可靠覆盖及新增母系，合并时重新检查划分隔离。

频率和上限是本批选样设置，不是物理可行域或最终配额；利用历史标签筛选的结果不代表随机结构或生成器命中率。证据保存于 `runs/20261122/EXP-DAT-158_202611221340/`。

当前已选79个候选；其源池哈希与原始粗带边均已核对，且候选和参照的周期对称近重复筛查未发现冲突，密集复核已完成，其中61个保留稳定开隙。[选样与源证据](../../runs/20261122/EXP-DAT-158_202611221340/source_evidence.json) · [近重复筛查](../../runs/20261122/EXP-DAT-158_202611221340/near_summary.json)

[密集复核结果](../../docs/results/data-provenance/EXP-DAT-158-B9多频历史库存续补.md)
