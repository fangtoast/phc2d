---
title: EXP-DAT-165 B8B9高频库存续补
summary: 复用开发侧剩余粗频谱补充B8与B9多个频率区域。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-154, EXP-DAT-158, EXP-DAT-161, EXP-DAT-162, EXP-DAT-163, EXP-DAT-164]
---

# EXP-DAT-165 B8B9高频库存续补

当前每带对800个开发晶胞的唯一分配中，B8–B9、B9–B10分别缺93、116个。复用已有81点十带开发频谱，按配置中的多频率各选最多8个粗开隙候选，按目标裕量与掩膜哈希确定顺序，同一母系或掩膜只选一次。[当前配额](../../runs/20261122/EXP-DAT-160_202611221400/mixed_v36_validation.json) · [配置](../../configs/research/exp_dat_165_b8_b9_existing_coarse.yaml)

排除已入库与在途对象，核验原始带边、来源池和哈希，检查候选与开发、冻结评估及并行候选的周期对称近重复；通过者做密集全布里渊区和分辨率复核，报告各频率稳定开隙及可靠目标覆盖，合并前再次核验划分隔离。

预选频率和上限不定义物理可行域或最终配额；历史标签筛选结果不能代表随机结构或生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-165_202611221450/`。

已选取并核验47个候选，其中 B8 为28个、B9 为19个；全部通过本轮近重复筛查，密集复核已完成，B8与B9分别保留20个与18个稳定开隙。[来源证据](../../runs/20261122/EXP-DAT-165_202611221450/source_evidence.json) · [近重复筛查](../../runs/20261122/EXP-DAT-165_202611221450/near_summary.json)

[密集复核结果](../../docs/results/data-provenance/EXP-DAT-165-B8B9高频库存续补.md)
