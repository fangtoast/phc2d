---
title: EXP-DAT-124 稀缺带对冻结评估补样
summary: 为B5、B8、B9补充预先分离的频率目标评估候选。
page_type: plan
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
plan_state: completed
effective_date: 2026-11-22
related_results: [EXP-DAT-112, EXP-DAT-117, EXP-DAT-120]
---

# EXP-DAT-124 稀缺带对冻结评估补样

现有独立评估候选中 B5、B8、B9 的数量不足。本实验预先固定验证与测试各768个新母体，每侧按256个分别设置 B5 / 0.64、B8 / 0.80、B9 / 0.82；先与已有开发、在算、冻结评估结构和母体筛重，再用固定 PWE 参数生成候选。[配置](../../configs/research/exp_dat_124_frozen_multiband_guidance.yaml) · [现有配额](../../runs/20261122/EXP-DAT-119_202611220710/mixed_v31_quota_assignment.json)

通过筛查的后代统一做81点十带 MPB，每个带对和划分按预先固定顺序最多取64个该带对粗开隙候选做密集波矢与分辨率复核，并记录各目标频率的粗覆盖与可靠覆盖。母体划分和候选顺序必须在本批物理标签产生前固定，测试数据不参与训练和参数选择；此后开发候选需排除本批全部母体与后代。

固定引导与粗筛影响分布。344个粗开隙候选经密集复核确认184个保持开隙，B8和B9测试组没有确认对应目标频率的覆盖。结果服务于评估数据补齐，不是生成器筛选前命中率，也不是最终满足频率覆盖约束的划分。[复核结果](../../docs/results/data-provenance/EXP-DAT-124-稀缺带对冻结评估粗筛.md) · [分组与划分检查](../../runs/20261122/EXP-DAT-124_202611220800/evaluation_split_validation.json)
