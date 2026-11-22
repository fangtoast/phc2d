---
title: EXP-DAT-118 B6 扩充标签频率选样回放
summary: 用新增开发侧粗带边标签检验目标频率主动选样与随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-089, EXP-DAT-090, EXP-DAT-115]
---

# EXP-DAT-118 B6 扩充标签频率选样回放

检验增加完整开发侧粗带边标签后，B6–B7 的目标频率选样是否在相同查询预算下优于随机选样。此前 EXP-DAT-090 的新候选前瞻比较未显示频率选样优势；本实验是改进后的回放，不覆盖独立前瞻验证。[配置](../../configs/research/exp_dat_118_b6_frequency_replay.yaml) · [既有对照](../../docs/results/data-provenance/EXP-DAT-090-B6频率前瞻粗筛.md)

合并 EXP-DAT-089 开发侧数据与 EXP-DAT-115 的全部已计算候选，包括闭隙和开隙样本。根据母系分离初始训练、可查询池和模型验证，固定三个随机种子、每轮 64 次查询、三轮及相同模型训练预算；分别比较 0.65 和 0.67 目标条件选样与随机选样的粗覆盖、频率交叉覆盖和带边误差。所有标签均为已有 81 点 MPB 结果；记录候选、标签、划分和模型哈希。

结果按种子和轮次报告，保留不利结果；目标是判断是否值得在独立新母体池进行冻结模型前瞻比较。回放使用已经求解的数据，不能声称节省实际 MPB 计算，也不代表密集复核结果、生成器命中率或最终测试集表现。[回放结果](../../docs/results/data-provenance/EXP-DAT-118-B6扩充标签频率选样回放.md) · [原始证据](../../runs/20261122/EXP-DAT-118_202611220700/comparison.json)
