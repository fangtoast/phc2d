---
title: EXP-DAT-022 B3候选池补全搜索
summary: 补算已有 512 结构开发池中尚未计算的 273 个硬掩膜。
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
related_results: [EXP-DAT-015]
---

# EXP-DAT-022 B3候选池补全搜索

EXP-DAT-015 和 018 在同一 512 结构开发池中已求解 239 个不同晶胞，B3–B4 / 0.46 尚未找到命中。本实验对剩余 273 个硬掩膜全部补算 r64、9×9 全 BZ 十带 MPB，保留各结构频谱与原候选身份。汇总 0.46 和 0.49 的粗筛命中、母系与几何类型，命中再按数值协议密集复核。[配置](../../configs/research/exp_dat_022_b3_pool_completion.yaml)

这是补全一个已探索候选池，用于寻找更多物理候选及衡量该池的总覆盖；不作为独立母体上主动学习效率的验证，也不能用粗筛命中代替密集复核。
