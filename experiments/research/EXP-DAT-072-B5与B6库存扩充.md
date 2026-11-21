---
title: EXP-DAT-072 B5 与 B6 库存扩充
summary: 按多频率从历史开隙晶胞补充稀缺带对开发数据。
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
related_results: [EXP-DAT-065, EXP-DAT-067]
---

# EXP-DAT-072 B5 与 B6 库存扩充

从历史正带隙库存中，按 B5–B6 和 B6–B7 的11个频率各选8个不同晶胞；旧标签允许目标与带隙相距最多0.01。频率仅用于扩大覆盖，不能假设其全部可实现。[配置](../../configs/research/exp_dat_072_rare_stock_expansion.yaml)

排除已有开发集、历史候选和预测器验证对象；再对冻结评估参考及本批结构执行1%像素周期对齐近重复筛查，隔离匹配项。通过者逐个执行密集全 BZ 与空间分辨率 MPB，记录正带隙和目标覆盖的留存以及计算成本，并将稳定结果按来源谱系合入开发集。

与 EXP-DAT-067 的随机母体搜索分别统计，库存候选经旧标签预选，留存率不能作为两种搜索方式的公平效率比较，也不是生成器命中率。
