---
title: EXP-DAT-094 B5B6 候选其他带对复核
summary: 复用既有全带边，扩充其他带对的不同开发母系。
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
related_results: [EXP-DAT-067, EXP-DAT-079, EXP-DAT-091, EXP-DAT-094]
---

# EXP-DAT-094 B5B6 候选其他带对复核

EXP-DAT-067 的1024个 B5/B6 引导候选已有81点九带对带边。排除已复核对象、已入库掩膜及当前开发集已出现的记录母系，从 B4、B7、B8、B9 粗带隙大于0.005的候选构造晶胞—带对二部图；每晶胞至多分配一次、每带对至多64个，以最大流固定选样。[配置](../../configs/research/exp_dat_094_reuse_b56_coarse_other_bands.yaml)

固定候选先与当前开发集、在算候选以及全部新冻结验证/测试母体和后代进行40像素周期平移与 D4 近重复筛查，并继承原批次筛查；隔离匹配后，对其余候选的分配带对执行密集全 BZ 及分辨率复核。记录全部失败、母系、频谱和参考频率覆盖；不因筛重或复核失败对已知标签自适应回填。粗开隙预选结果不是随机结构或生成器命中率。

复核结果见 [EXP-DAT-094 结果](../../docs/results/data-provenance/EXP-DAT-094-跨带对复核.md)。
