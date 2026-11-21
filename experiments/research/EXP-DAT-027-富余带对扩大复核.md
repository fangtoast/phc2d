---
title: EXP-DAT-027 富余带对扩大复核
summary: 扩大四个富余带对的旧结构硬掩膜密集复核规模。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-021]
---

# EXP-DAT-027 富余带对扩大复核

在EXP-DAT-021的四个带对、八个频率上各从旧频谱覆盖目标的源记录中再选择32个候选，共256个。排除主动学习验证池、32个已复核或已提交批次清单中的来源，以及这些清单或验证池中的周期等价硬掩膜；各来源、掩膜、清单哈希及随机种子记录于输入清单。所选全为开发侧。

每8个候选组成一个物理计算分片，直接按备案的全BZ密集采样和空间分辨率协议复核。按带对与频率统计正带隙、可靠目标覆盖、闭隙和成本；这些是按旧标签预选后的结果，不是未筛选晶胞的命中率。[配置](../../configs/research/exp_dat_027_stock_expansion.yaml)
