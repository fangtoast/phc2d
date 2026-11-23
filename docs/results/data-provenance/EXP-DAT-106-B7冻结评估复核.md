---
title: EXP-DAT-106 B7 冻结评估复核
summary: 冻结 B7 验证与测试候选的密集复核。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-106
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 验证和测试侧各96个粗开隙候选密集复核及划分检查
dataset_scope: EXP-DAT-091预先冻结的验证与测试候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-106_202611220430
---

# EXP-DAT-106 B7 冻结评估复核

验证侧96个 B7 粗开隙候选中，71个经密集复核后稳定开隙，其中1个可靠覆盖0.57；测试侧96个中56个稳定开隙，没有可靠覆盖0.57。候选在已有81点粗标签基础上选出，属于冻结评估结构，不能用作训练数据，也不能将通过率解释为生成器命中率。[验证复核](../../../runs/20261122/EXP-DAT-106_202611220430/validation_refinement_results.json) · [测试复核](../../../runs/20261122/EXP-DAT-106_202611220430/test_refinement_results.json) · [实验方案](../../../experiments/research/EXP-DAT-106-B7冻结评估补样.md)

新增的0.57样本在粗算时的 B7 上带边约0.569951，密集复核的带隙区间约为0.563192–0.570910，数值不确定度约0.000113；以收紧后的复核区间判断为覆盖。粗算与密集复核的求解分辨率不同，因此不能仅凭粗算未覆盖断定更高分辨率下也不会覆盖。[认证数据](../../../data/generated/exp_dat_106_b7_validation_verified_v1/manifest.json)

127个稳定开隙结构及其记录母系各不相同，与当时开发集及原评估集没有完全相同的掩膜或归一化母系；在本批计算前已执行近重复检查。更新后的混合集包含5,031个结构，归一化母系没有跨划分重叠。数量匹配中 B7 验证与测试各可分配100个，但其余带对仍不足，且此匹配未约束频率覆盖，不能作为最终验收。[划分检查](../../../runs/20261122/EXP-DAT-106_202611220430/evaluation_split_validation.json) · [数量匹配](../../../runs/20261122/EXP-DAT-106_202611220430/mixed_v10_validation.json)
