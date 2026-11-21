---
title: EXP-DAT-086 B5 独立周期场补样
summary: 用新的独立周期场和固定物理引导补充稀缺 B5 开隙晶胞。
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
related_results: [EXP-DAT-067, EXP-DAT-079, EXP-DAT-086]
---

# EXP-DAT-086 B5 独立周期场补样

B5–B6 是当前开发集中数量最少的带对。使用独立种子生成256个开发母体，固定 B5 / 0.65 的 PWE 参数各产生一个二值后代；此前结果和本批 MPB 标签不用于动态调整引导参数。[配置](../../configs/research/exp_dat_086_b5_independent_fields.yaml)

母体先与已有开发及冻结评估参考按周期平移、D4 对称和40像素阈值筛重；后代与参考、母体和其他后代再次筛重，允许与自身母体匹配，其余近匹配隔离。筛查通过的后代全部执行81点十带 MPB，对 B5 粗开隙者做密集全 BZ 与空间分辨率复核；记录全部失败和实际成本。只有稳定开隙且与已入库和正在复核批次去重通过的晶胞入开发集。

0.65是引导及观察频率；连续频率由最终认证带边决定。PWE 引导的留存比例不代表随机结构或生成器的命中率；记录母系不等于独立形貌族。

粗筛、密集复核与合并见 [B5独立场结果](../../docs/results/data-provenance/EXP-DAT-086-B5独立场粗筛.md)。
