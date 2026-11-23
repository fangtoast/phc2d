---
title: EXP-DAT-112 冻结周期场评估续建
summary: 为九带对补充预先独立冻结的验证与测试母体。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-053, EXP-DAT-106]
---

# EXP-DAT-112 冻结周期场评估续建

当前评估候选中，除 B7 外多数带对尚不足100个。沿用 EXP-DAT-053 的独立周期场，预先生成并冻结验证与测试各1024个新母体，记录全部掩膜、母系、随机种子和划分。任何本批物理计算前，按周期平移与方格对称性排除当前开发、评估及并行开发候选；对候选和参考做1%像素近重复检查，隔离近重复样本。未来开发样本必须排除本批全部冻结候选及母系。[配置](../../configs/research/exp_dat_112_frozen_fields_expansion.yaml)

通过筛重的晶胞以81点十带 MPB 粗算。每个划分按固定清单顺序建立晶胞与正带隙带对的二部图，每晶胞最多分配一次、每带对最多50个，最大流选样；所选晶胞做密集波矢与分辨率复核。保留失败和缺额，不根据本批测试结果调整选样或训练模型。数据分布受独立周期场生成和粗开隙筛选影响，不代表自由结构全域或生成器命中率；该批亦不保证稀缺带对配额能够补足。
