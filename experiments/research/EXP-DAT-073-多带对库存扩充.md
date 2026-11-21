---
title: EXP-DAT-073 多带对库存扩充
summary: 从历史频谱库存补充五个带对的多频率开发晶胞。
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
related_results: [EXP-DAT-065, EXP-DAT-070]
---

# EXP-DAT-073 多带对库存扩充

对 B1、B4、B7、B8、B9 各选择两个目标频率，每个目标从已有采样频谱中选择32个不同晶胞。频率根据当前库存余量及覆盖需求确定，用于开发扩充，不代表可实现范围的边界。[配置](../../configs/research/exp_dat_073_multiband_stock_expansion.yaml)

候选排除现有开发集、已选历史结构及冻结评估参考，对其余候选执行1%像素周期对齐近重复筛查，再用密集全 BZ 与空间分辨率 MPB 逐结构复核，记录数值稳定开隙、目标覆盖及计算成本。合并时保留来源谱系和掩膜并重新执行周期等价去重。旧标签预选的留存率不能视为随机结构或生成器命中率。
