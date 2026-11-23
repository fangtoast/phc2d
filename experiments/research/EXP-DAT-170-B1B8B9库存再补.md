---
title: EXP-DAT-170 B1B8B9库存再补
summary: 排除在途候选后继续复核三个缺口带对的历史开发粗频谱。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-23
related_results: [EXP-DAT-162, EXP-DAT-165, EXP-DAT-166, EXP-DAT-167, EXP-DAT-168]
---

# EXP-DAT-170 B1B8B9库存再补

混合集 v39 的开发侧 B1、B8、B9 仍分别缺63、47、81个唯一分配名额；EXP-DAT-168 分别有50、57、53个候选待复核。继续复用历史81点开发频谱，每个带对最多选择64个粗开隙大于0.005的对象：粗带隙中心按0.02分箱，轮流按开隙宽度降序、掩膜哈希升序选择，同一母系或掩膜只选一次。[当前分配](../../docs/results/data-provenance/EXP-DAT-162-混合集v39审计.md) · [前一批方案](EXP-DAT-168-B1B8B9库存续补.md) · [配置](../../configs/research/exp_dat_170_b1_b8_b9_inventory.yaml)

排除已入库、已选和在途候选，核对原始频谱来源与哈希，对候选与冻结评估、开发及在途结构做周期对称近重复筛查。通过者进行密集全布里渊区与分辨率复核；分别报告带对、粗中心区间、稳定开隙和可靠目标覆盖。合并后重新检查划分与全局唯一配额。

粗带隙中心用于分布选样，不定义可行频域。历史粗标签预选后的复核比例不能代表随机结构或生成器筛选前命中率；最终频率覆盖以合并结果为准。证据保存在 `runs/20261123/EXP-DAT-170_202611230300/`。

151个筛重后候选密集复核，B1、B8、B9 分别保留9、35、28个稳定开隙，已纳入混合集 v41。[复核结果](../../docs/results/data-provenance/EXP-DAT-170-B1B8B9库存复核.md) · [并库审计](../../docs/results/data-provenance/EXP-DAT-162-混合集v41审计.md)
