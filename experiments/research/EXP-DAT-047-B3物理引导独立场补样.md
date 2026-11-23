---
title: EXP-DAT-047 B3物理引导独立场补样
summary: 检验平面波近似引导独立场是否能提升实际MPB目标覆盖。
page_type: plan
status: draft
audience: 数据与物理逆向研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 3 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-043, EXP-DAT-046]
---

# EXP-DAT-047 B3物理引导独立场补样

从 EXP-DAT-043 的2048个独立场以固定随机种子选32个母体，选择过程不使用其物理标签。对每个硬掩膜，以连续材料参数为变量，用既有平方晶格 TE 平面波近似优化 B3–B4 / 0.46 的中心和目标宽度，同时记录二值化前后的近似带边；参数和步数事先固定。最终以0.5阈值重新得到硬掩膜，排除与冻结验证、测试及已知开发几何周期等价者。[配置](../../configs/research/exp_dat_047_b3_pwe_field_search.yaml)

采用配对对照：原始母体复用 EXP-DAT-043 的81点硬掩膜MPB标签，优化后晶胞按相同物理协议重新计算；报告32次提案中有效不同掩膜、目标粗命中、每对差异及运行成本，对粗命中执行密集复核。平面波预测和连续结构优化不是物理成功，最终只按二值晶胞的MPB结果计数。该试点属于开发探索，不把同母变形视作独立母系，也不替代最终生成器的筛选前命中率。
