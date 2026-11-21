---
title: EXP-DAT-066 B3 其他频率主动选样
summary: 在独立开发母体上对 B3 的 0.49 频率比较模型和随机选样。
page_type: plan
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-21
superseded_by: null
related_results: [EXP-DAT-055, EXP-DAT-062]
---

# EXP-DAT-066 B3 其他频率主动选样

EXP-DAT-062 在 B3 / 0.46 的单次候选池中观察到主动选样优于随机。用 EXP-DAT-055 的另一组512个 B3 / 0.49 开发标签训练相同分类器，从 EXP-DAT-064 的256个开发母体生成0.49引导候选，在产生这些候选的 MPB 标签之前固定模型、各64次随机与模型选样及随机种子。[配置](../../configs/research/exp_dat_066_active_b3_049.yaml)

候选与冻结评估和其他开发结构做周期对齐近重复筛查，合格后对两组选中的晶胞进行相同的81点 MPB 查询，并密集复核粗覆盖者；统计每64次查询中已确认的可靠覆盖数量、两组重叠及成本。母体和 EXP-DAT-064 的开发候选保持同一谱系，不跨评估划分。此实验训练单独的0.49分类器，用来检验选样在另一个频率是否有效；它不证明同一模型的连续频率泛化。
