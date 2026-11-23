---
title: EXP-DAT-110 B5 剩余候选跨带对复核
summary: 复用 B5 候选的完整粗带边补充其他带对。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-097, EXP-DAT-108]
---

# EXP-DAT-110 B5 剩余候选跨带对复核

复用 EXP-DAT-108 的完整十带粗算，排除 B5 粗开隙且正在复核的晶胞，每个晶胞至多分配给一个其他带对。按 B1、B6、B7、B8、B9、B4 的顺序选择粗带隙宽度大于0.005的晶胞，每对最多64个，优先覆盖指定探索频率与更宽带隙。[配置](../../configs/research/exp_dat_110_b5_source_other_bands.yaml) · [来源](../../docs/results/data-provenance/EXP-DAT-108-B5剩余候选粗筛.md)

提交密集 MPB 前，晶胞与当前开发集、冻结验证测试候选、并行开发候选及彼此执行周期对齐近重复检查。保留全部筛除与复核结果；物理引导和带对优先顺序影响样本分布，不能将其作为随机结构开隙率。
