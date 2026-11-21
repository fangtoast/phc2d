---
title: EXP-DAT-061 B1 冻结验证粗筛
summary: B1验证候选中15个粗覆盖0.29，引导配对控制未显示改善。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-061
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 512个冻结验证后代和32个配对母体的81点MPB
dataset_scope: B1 / 0.29 独立验证候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-061_202611212020
---

# EXP-DAT-061 B1 冻结验证粗筛

先固定的512个验证后代均完成81点 MPB，其中 **15个**在粗采样下覆盖 B1–B2 / 0.29，全部进入密集复核。[固定复核选择](../../../runs/20261121/EXP-DAT-061_202611212020/refine_inputs/manifest.json)

几何筛查中509个后代与各自母体在40像素阈值内相近，但没有与其他参考或其他母体的近匹配。[筛查](../../../runs/20261121/EXP-DAT-061_202611212020/child_near_summary.json) 另以物理求解前固定的前32对母体与后代作对照，两者均为 **0/32** 粗覆盖0.29；当前结果未显示引导带来的目标覆盖改善。[配对对照](../../../runs/20261121/EXP-DAT-061_202611212020/paired_control.json) 15个粗覆盖候选中14个保持稳定正带隙、6个可靠覆盖0.29；加入混合集后，B1 验证侧可分配满10个。[密集复核](../../../runs/20261121/EXP-DAT-061_202611212020/validation_0_290_results.json) · [频率约束分配](../../../runs/20261121/EXP-DAT-059_202611212000/mixed_v7_frequency_assignment.json)
