---
title: EXP-DAT-105 B7 独立候选主动选样
summary: 在新母体池比较固定模型的两个频率选样与随机选样。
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
related_results: [EXP-DAT-101, EXP-DAT-104]
---

# EXP-DAT-105 B7 独立候选主动选样

EXP-DAT-104 的0.57回放存在选样信号，同一预测下切换0.56和0.57会改变选中结构。本实验固定0.57目标组首个登记种子20261431的第一轮三个 ConvNeXt 检查点，使用新种子生成512个开发母体，分别以0.56、0.57引导各256个后代。[配置](../../configs/research/exp_dat_105_b7_independent_acquisition.yaml) · [回放结果](../../docs/results/data-provenance/EXP-DAT-104-B7频率选样回放.md)

母体及后代分别对已有开发、冻结评估与在算候选做近重复筛查。对筛重后的整池由同一模型预测一次九带对带边，针对0.56、0.57各选64个，并共享64个随机对照；在任何本批 MPB 标签产生前固定模型、掩膜、名单与交集，再对三组并集执行81点 MPB。分别报告两个目标和交叉频率粗覆盖，并对任一目标粗覆盖的并集做密集全 BZ 与分辨率复核。

模型是在观察 EXP-DAT-104 回放后选定，新候选来自两种固定 PWE 引导分布。单次前瞻结果不能证明全部几何族或生成器的连续频率能力；粗筛未覆盖者未密集复核，不能据此断言物理不可行。
