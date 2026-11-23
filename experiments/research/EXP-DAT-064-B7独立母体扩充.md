---
title: EXP-DAT-064 B7 独立母体扩充
summary: 用新母体扩充 B7 目标频率的开发样本并检验密集复核留存。
page_type: plan
status: draft
audience: 数据与生成式逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-056, EXP-DAT-060]
---

# EXP-DAT-064 B7 独立母体扩充

EXP-DAT-060 的512个开发候选中35个粗覆盖0.57，经密集复核有14个可靠覆盖。为增加 B7–B8 的独立开发母系，按固定种子产生1,024个新随机场母体，以同一 PWE 引导设置生成目标为0.57的二值后代。[配置](../../configs/research/exp_dat_064_b7_guided_expansion.yaml)

母体与后代分别对既有冻结评估、开发参考和批内对象做40像素周期对齐近重复筛查，合格后用81点全 BZ MPB 粗筛，再对粗覆盖者密集复核。记录带边、不确定度、母系及去重后的增量；对照 EXP-DAT-060 的粗覆盖率和密集留存，不把新种子当成新形貌族，也不将物理优化命中视为生成器命中率。
