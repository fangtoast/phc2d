---
title: EXP-DAT-128 B8独立候选主动选样前瞻对照
summary: 使用新母体和冻结模型检验B8目标频率选样相对随机选样的物理结果。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-122, EXP-DAT-127]
---

# EXP-DAT-128 B8独立候选主动选样前瞻对照

EXP-DAT-127 在已有标签的回放中，B8–B9 的 0.80、0.84 目标选样优于同预算随机选样。本实验用新候选和冻结模型检验该信号能否在新 MPB 查询后出现。[回放结果](../../docs/results/data-provenance/EXP-DAT-127-B8频率主动选样回放.md) · [配置](../../configs/research/exp_dat_128_b8_prospective_acquisition.yaml)

生成512个开发母体，两个频率各引导256个，与历史、冻结评估和并行候选筛查近重复。冻结 EXP-DAT-127 中预定的第一轮模型，在新候选的 MPB 标签产生前分别选择两个频率条件组和一个共用随机组，各64个；记录选样、重叠及校验和。对选中并集进行81点 MPB，对任一目标粗覆盖者再做密集全布里渊区及分辨率复核，分别报告每组查询次数、粗开隙、粗覆盖和密集确认覆盖。

母体、引导和选样保持冻结评估集以外；结果只适用于本次候选分布与固定模型，粗筛阴性不代表物理上不可能。该实验检验候选选择效率，不是生成器筛选前命中率。原始证据保存于 `runs/20261122/EXP-DAT-128_202611220840/`。

新候选池已完成前瞻对照和7个粗覆盖结构的密集复核，两个条件组各确认1个目标命中，随机组均为0；小样本结果仍需新池复验。[对照结果](../../docs/results/data-provenance/EXP-DAT-128-B8前瞻对照粗筛.md)
