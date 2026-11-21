---
title: EXP-DAT-046 独立场稀缺带对复核
summary: 对独立场粗开隙中B3、B5、B6和B2候选进行密集复核。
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
related_results: [EXP-DAT-043]
---

# EXP-DAT-046 独立场稀缺带对复核

EXP-DAT-043 的2,048个独立开发场均有81点十带频谱。按 B3、B5、B6、B2 顺序分别最多选取12、40、30、20个粗开隙晶胞；同一掩膜只分配一次。每组优先保留粗带隙覆盖其两个开发目标频率的结构，其余从开隙候选随机抽取；记录随机种子、粗标签和模型选样来源。分组直接进行密集全BZ采样及分辨率复核，入库按稳定正带隙判断，两个目标频率按数值不确定度另计。[配置](../../configs/research/exp_dat_046_independent_field_refine.yaml)

该批基于已观察的粗频谱选样，仅作为开发数据，不能作为随机或生成器命中率。每个场有独立随机种子，但仍需检查参数与几何近似，不能把随机种子简单等同独立拓扑。
