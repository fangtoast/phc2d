---
title: EXP-DAT-106 B7 冻结评估补样
summary: 从既有冻结验证与测试候选中补充 B7 其他频段开隙。
page_type: plan
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
plan_state: active
effective_date: 2026-11-22
superseded_by: null
related_results: [EXP-DAT-091, EXP-DAT-101]
---

# EXP-DAT-106 B7 冻结评估补样

EXP-DAT-091 的验证、测试母体及其后代在 MPB 标签产生前冻结，每组已有 B7 / 0.57 目标候选完成密集复核。本实验利用同批剩余的81点 B7 粗开隙，在每个冻结划分中随机选择至多96个候选，补充其他频段的验证与测试结构。[配置](../../configs/research/exp_dat_106_b7_frozen_evaluation_expansion.yaml) · [冻结评估结果](../../docs/results/data-provenance/EXP-DAT-091-B7独立评估粗筛.md)

排除已密集复核、已入混合集的晶胞及其记录母系；仅从粗开隙大于0.005的剩余候选中按固定种子选取，每晶胞一次，不以密集结果回填。对选中结构与当前开发集、现有评估集和在算开发候选做额外近重复检查，再按冻结的原始划分执行密集全 BZ 与分辨率复核。保留全部失败、原始母系、频谱和数值误差。

这些晶胞按已有粗标签筛选，验证和测试数据的分布因该筛选而改变；它们用于建设独立结构划分，不用于模型训练或参数选择。不能把其复核通过率当成生成器命中率。原计划预期不会增加0.57目标样本，但验证侧96个候选的密集复核发现1个可靠覆盖0.57；粗算与密集复核的分辨率不同，最终以认证区间和误差为准。[验证结果](../../runs/20261122/EXP-DAT-106_202611220430/validation_refinement_results.json)
