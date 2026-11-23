---
title: EXP-DAT-120 B8与B9多频独立场补样
summary: 使用独立周期场和物理引导补充两对高阶带隙开发候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-110, EXP-DAT-116]
---

# EXP-DAT-120 B8与B9多频独立场补样

B8–B9 与 B9–B10 在当前全局唯一掩膜配额计算中分别仅可分配359、361个开发晶胞，距各800个目标仍有明显缺口；部分频率的样本更少。[配额计算](../../runs/20261122/EXP-DAT-116_202611220610/mixed_v30_quota_assignment.json) · [逐频率统计](../../runs/20261122/EXP-DAT-116_202611220610/development_frequency_profile.json)

使用新种子生成1,024个开发母体，固定四组各256个：B8分别引导至0.76、0.82，B9分别引导至0.78、0.88。这些是覆盖较少但已有样本的探索频率，不是物理可行域边界。母体及后代与已有开发数据、并行候选、冻结评估母体及后代做周期对齐近重复检查；保留自身母体邻近记录并隔离其他匹配。[配置](../../configs/research/exp_dat_120_b8_b9_frequency_fields.yaml)

对通过筛查的候选做81点 MPB，并对各自目标带对粗开隙候选做密集全 BZ 与分辨率复核。按带对、引导频率分别报告候选数、粗开隙、稳定开隙、可靠目标覆盖、母系和成本，保留失败与频率交叉覆盖。仅将稳定正开隙的开发侧结构并入训练候选库。引导参数及粗算不构成独立测试、真实全 BZ 极值证明或生成器筛选前命中率。[复核结果](../../docs/results/data-provenance/EXP-DAT-120-B8与B9多频粗筛.md)
