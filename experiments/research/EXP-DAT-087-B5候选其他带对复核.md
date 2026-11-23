---
title: EXP-DAT-087 B5 候选其他带对复核
summary: 复用新 B5 物理引导候选的全带边，筛选其他带对的密集复核候选。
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
related_results: [EXP-DAT-086, EXP-DAT-087]
---

# EXP-DAT-087 B5 候选其他带对复核

EXP-DAT-086 的256个新母体后代已完成81点十带 MPB，除 B5 外还有其他带对粗开隙。排除已送 B5 密集复核的晶胞，从 B1、B4、B6、B7、B8、B9 的采样带隙大于0.005者构造晶胞—带对二部图；每晶胞最多分配一次、每带对最多64个，以最大流选取尽可能多的互不相同晶胞。[配置](../../configs/research/exp_dat_087_reuse_b5_coarse_other_bands.yaml)

固定分配后逐候选执行对应带对的密集全 BZ 与空间分辨率复核，保留原始频谱、来源与母系；参考频率仅用于观察覆盖。新批及 EXP-DAT-086 的晶胞相互排除，并均沿用此前近重复筛查；复核失败不计入开发集，未选对象不据此判为不可行。粗标签仅用于选样，不能代表稳定开隙或随机结构命中率。

各带对复核及合并结果见 [其他带对复核结果](../../docs/results/data-provenance/EXP-DAT-087-其他带对复核结果.md)。
