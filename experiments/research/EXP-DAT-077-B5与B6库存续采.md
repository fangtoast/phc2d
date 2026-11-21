---
title: EXP-DAT-077 B5 与 B6 库存续采
summary: 继续筛选并复核稀缺带对的历史正带隙候选。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-072]
---

# EXP-DAT-077 B5 与 B6 库存续采

沿用 EXP-DAT-072 的开发库存筛选和密集 MPB 流程，针对 B5 与 B6 各两个频率各选择24个尚未使用的不同晶胞；允许目标与旧带隙相距最多0.01。目的为补充数值稳定的正带隙结构，目标覆盖需以新求解为准。[配置](../../configs/research/exp_dat_077_rare_stock_expansion.yaml) · [前批复核](../../docs/results/data-provenance/EXP-DAT-072-B5与B6库存复核.md)

排除已有候选与冻结评估参考，执行1%像素周期对齐近重复筛查，对通过者执行密集全 BZ 与空间分辨率复核。按频率、来源和母系记录有效开隙与可靠覆盖数；库存预选结果不得解释为随机结构或生成器命中率。

96个候选已完成复核，结果见[库存续采结果](../../docs/results/data-provenance/EXP-DAT-077-B5与B6库存续采结果.md)。
