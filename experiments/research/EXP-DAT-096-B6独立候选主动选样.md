---
title: EXP-DAT-096 B6 独立候选主动选样
summary: 在全新候选池前瞻对照固定带边预测器与随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-090, EXP-DAT-092, EXP-DAT-093, EXP-DAT-096]
---

# EXP-DAT-096 B6 独立候选主动选样

EXP-DAT-093 在先前前瞻池的剩余部分观察到条件选样优势，该池受旧选样规则影响。本实验使用新的独立种子和此前固定的 EXP-DAT-092 ConvNeXt 集合，检验这个优势能否在未计算过 MPB 的新候选上复现。[配置](../../configs/research/exp_dat_096_b6_independent_acquisition.yaml) · [前次结果](../../docs/results/data-provenance/EXP-DAT-093-B6改进预测器前瞻粗筛.md)

生成512个开发母体，分别以0.65和0.67引导各256个后代。母体及后代均与已有开发数据、在算候选以及冻结评估母体和后代做近重复检查。冻结后对整个候选池预测带边，针对两个频率各选64个，并固定共享的64个随机对照，保存掩膜、模型、选样及来源哈希，再对三组并集执行81点 MPB。

报告每组开隙数、两个目标的交叉粗覆盖、组间重叠、计算成本；对任一目标粗覆盖的并集做密集全 BZ 和分辨率复核，报告可靠覆盖。未做密集复核的粗筛未覆盖候选不视为物理不可能。本实验的候选来自固定 PWE 引导分布，结果检验该分布下的选样效率，不是生成器筛选前命中率，也不单独证明全部频率与带对的泛化。

复核结果见 [EXP-DAT-096 结果](../../docs/results/data-provenance/EXP-DAT-096-B6独立候选粗筛.md)。
