---
title: EXP-DAT-098 B1 多频率独立场补样
summary: 以四个探索频率生成新的 B1 独立开发候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-084, EXP-DAT-095, EXP-DAT-097, EXP-DAT-098]
---

# EXP-DAT-098 B1 多频率独立场补样

当前 B1–B2 开发集仅291个稳定开隙结构。生成1024个独立开发母体，分别以0.27、0.29、0.31、0.33引导各256个后代，探索补充带隙与频率覆盖。[配置](../../configs/research/exp_dat_098_b1_multifrequency_fields.yaml)

这些频率按现有 B1 带隙中点分布选取：中位数约0.300，10%和90%分位数约0.279、0.320；0.29和0.31位于主要覆盖区，0.27和0.33探索两侧。它们是本批可调整的提案目标，不构成可行频率边界或最终验收频率。[中点分布](../../runs/20261122/EXP-DAT-094_202611220230/b9_merge/b1_frequency_distribution.json)

母体与后代分别同已有开发、全部冻结评估母体和后代及在算候选做近重复筛查；仅允许后代与自身母体匹配，其他匹配隔离。通过筛查的后代全部执行81点十带 MPB，所有 B1 粗开隙结构再执行密集全 BZ 与分辨率复核。分别记录四组样本数、稳定开隙、可靠目标覆盖、失败及成本，保留母系和掩膜身份。

复核结果见 [EXP-DAT-098 结果](../../docs/results/data-provenance/EXP-DAT-098-B1多频率粗筛.md)。
