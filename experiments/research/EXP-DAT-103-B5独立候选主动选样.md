---
title: EXP-DAT-103 B5 独立候选主动选样
summary: 在新候选上前瞻比较 B5 频率选样与随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-095, EXP-DAT-102]
---

# EXP-DAT-103 B5 独立候选主动选样

EXP-DAT-102 的0.66回放有选样信号，0.64没有一致优势。本实验固定0.66目标组第一个登记种子20261411的第一轮三个 ConvNeXt 检查点，使用新种子生成512个开发母体，分别以0.64、0.66引导各256个后代。[配置](../../configs/research/exp_dat_103_b5_independent_acquisition.yaml) · [回放结果](../../docs/results/data-provenance/EXP-DAT-102-B5频率选样回放.md)

母体及后代均对已有开发、冻结评估与在算候选做近重复筛查。对筛重后的整池用同一模型预测一次九带对带边，针对0.64、0.66分别选64个并共享64个随机对照；固定模型、名单、交集、掩膜和来源哈希后，才对三组并集执行81点 MPB。记录两个频率的交叉覆盖与计算成本，并对任一目标粗覆盖的并集做密集全 BZ 和分辨率复核。

模型与实验频率是在观察过 EXP-DAT-102 回放结果后选定，但本批候选的 MPB 标签在选样前未知。候选来自固定 PWE 引导分布，结果只检验该池的选样效果，不是生成器筛选前命中率；粗筛未覆盖者未做密集复核，不能据此断言物理不可行。
