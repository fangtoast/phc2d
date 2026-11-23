---
title: EXP-DAT-151 B3适配后前瞻选样
summary: 在新母体池对照改进带边模型与随机选样的目标频率命中。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-146, EXP-DAT-149, EXP-DAT-150]
---

# EXP-DAT-151 B3适配后前瞻选样

EXP-DAT-150 延长训练后带边误差及已知命中排序改善，但不能保证新候选的主动选样收益。本实验在独立新母体池上，固定该实验的60轮无正例加权、种子20261811模型，检验 B3–B4 / 0.57、0.59 的条件选样与随机选样。[配置](../../configs/research/exp_dat_151_b3_prospective.yaml) · [模型诊断](../../docs/results/data-provenance/EXP-DAT-150-B3稀缺正例训练.md)

生成512个新开发母体，在两个目标频率各引导256个；与历史、并行和冻结评估母体及后代筛查近重复。在本池任何 MPB 标签产生前，冻结同一模型的两个频率条件组及共用随机组各64个。对去重并集做81点 MPB，对任一目标粗覆盖候选做密集全布里渊区及空间分辨率复核，记录选样重叠、可靠命中、物理查询及不利结果。

模型根据既有开发诊断选定，评估池必须保持独立；单池结果不证明九带对普遍泛化，也不代表生成器筛选前命中率。证据保存于 `runs/20261122/EXP-DAT-151_202611221230/`。

22个不同粗覆盖候选的密集复核后，0.57条件组确认3个、随机组2个可靠命中；0.59条件组确认2个、随机组0个。[选样结果](../../docs/results/data-provenance/EXP-DAT-151-B3适配后前瞻粗筛.md)
