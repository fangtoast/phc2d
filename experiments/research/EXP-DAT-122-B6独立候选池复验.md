---
title: EXP-DAT-122 B6独立候选池复验
summary: 使用第二批新母体复验固定模型的频率选样与随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-118, EXP-DAT-119]
---

# EXP-DAT-122 B6独立候选池复验

EXP-DAT-119 在单个新池中经密集复核确认频率条件组分别有2、3个命中、共用随机组均为0；为检查结果能否复现，本实验使用另一个独立母体池与相同固定模型和查询预算。[前次结果](../../docs/results/data-provenance/EXP-DAT-119-B6扩充模型前瞻对照.md) · [配置](../../configs/research/exp_dat_122_b6_independent_acquisition.yaml)

生成512个开发母体，0.65、0.67各引导256个，并与已有开发、并行候选和冻结评估母体及后代做近重复筛查。预测并在本批 MPB 标签产生前固定两个频率条件各64个及共享随机64个，逐候选保存选样和哈希。对并集做81点 MPB，对任一目标粗覆盖者做密集全 BZ 与分辨率复核；分别报告查询、开隙、交叉频率覆盖、可靠目标命中、重叠及成本。

沿用相同模型与引导分布使两池结果可比较，但两池仍不足以证明九带对、全部频率或其他几何域泛化。粗筛未覆盖者未全部密集复核，不能据此视为物理不可行；结果不是生成器筛选前命中率。[第二池对照结果](../../docs/results/data-provenance/EXP-DAT-122-B6第二池前瞻对照.md)
