---
title: EXP-DAT-161 B1B5历史库存续补
summary: 复用开发侧历史粗频谱补充B1与B5不同频率的候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-126, EXP-DAT-154, EXP-DAT-156, EXP-DAT-158, EXP-DAT-160]
---

# EXP-DAT-161 B1B5历史库存续补

B1–B2 和 B5–B6 在当前每带对800个开发晶胞的唯一分配中分别缺107、141个。复用已有81点十带开发频谱，按配置的多个预选频率分别选最多16个粗开隙候选，按目标裕量与掩膜哈希确定顺序，同一母系或掩膜只选一次。[当前配额](../../runs/20261122/EXP-DAT-155_202611221310/mixed_v33_validation.json) · [配置](../../configs/research/exp_dat_161_b1_b5_existing_coarse.yaml)

排除现有数据与在途批次，验证来源池、原始带边及哈希，检查候选与开发、冻结评估及并行候选的周期对称近重复；对通过者做密集全布里渊区及空间分辨率复核，记录各频率可靠覆盖、来源和失败。合并前重新检查数据划分隔离。

频率和上限是本批设置，不定义物理可行域或最终配额。利用历史标签筛选的结果不代表随机结构或生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-161_202611221410/`。

97个候选复核后，B1与B5分别保留44个与22个稳定开隙。[复核结果](../../docs/results/data-provenance/EXP-DAT-161-B1B5历史库存续补.md)
