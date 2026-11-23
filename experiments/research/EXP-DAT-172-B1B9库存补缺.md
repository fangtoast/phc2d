---
title: EXP-DAT-172 B1B9库存补缺
summary: 在排除在途候选后继续复核B1与B9开发侧历史粗开隙结构。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-162, EXP-DAT-168, EXP-DAT-170, EXP-DAT-171]
---

# EXP-DAT-172 B1B9库存补缺

混合集 v40 的开发侧 B1、B9 分别缺36、40个唯一分配名额；EXP-DAT-170 有54、46个候选仍在复核。继续复用历史81点开发频谱，每个带对最多选64个粗开隙大于0.005的对象：粗带隙中心按0.02分箱，轮流按开隙宽度降序、掩膜哈希升序选择，同一母系或掩膜只选一次。[当前分配](../../docs/results/data-provenance/EXP-DAT-162-混合集v40审计.md) · [前一批方案](EXP-DAT-170-B1B8B9库存再补.md) · [配置](../../configs/research/exp_dat_172_b1_b9_inventory.yaml)

排除已入库与在途候选，并将 EXP-DAT-171 新母体纳入近重复参考；核对原始频谱与哈希。筛查通过者进行密集全布里渊区和分辨率复核，按带对与粗中心区间报告稳定开隙及可靠覆盖。EXP-DAT-171 后代筛查也纳入本批候选，避免并行批次间遗漏近重复。最终按合并审计核对划分和全局唯一配额。

粗中心仅用于分布选样；历史粗标签预选后的复核比例不代表随机结构或生成器筛选前命中率。证据保存在 `runs/20261123/EXP-DAT-172_202611230500/`。

113个通过筛重的候选密集复核后，B1、B9 分别有2、39个稳定开隙；已纳入混合集 v42。[复核结果](../../docs/results/data-provenance/EXP-DAT-172-B1B9库存复核.md)
