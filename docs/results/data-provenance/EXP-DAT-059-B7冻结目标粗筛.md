---
title: EXP-DAT-059 B7 冻结目标粗筛
summary: 预先冻结的B7目标候选在验证和测试侧各选出12个粗覆盖候选。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-059
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 511个冻结后代的81点MPB粗筛
dataset_scope: 固定母系的验证和测试B7目标候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-059_202611212000
---

# EXP-DAT-059 B7 冻结目标粗筛

验证和测试母体各256个，先于物理计算固定划分；后代近重复筛查隔离1个测试候选，其余511个均完成81点全 BZ MPB。验证组 **20/256**、测试组 **21/255** 在粗采样上覆盖 B7–B8 / 0.57；依预先固定顺序，两组各取12个密集复核。[固定复核选择](../../../runs/20261121/EXP-DAT-059_202611212000/refine_inputs/manifest.json) · [几何筛查](../../../runs/20261121/EXP-DAT-059_202611212000/child_near_summary.json)

母体近重复筛查未发现匹配。粗覆盖仅是待验证的候选，不是可靠目标覆盖或生成器命中率；被隔离的测试结构及其原划分保留在冻结清单中，不进入复核。

验证组12个候选全部保留稳定正带隙，其中8个可靠覆盖0.57；测试组12个候选中8个保留稳定正带隙、6个可靠覆盖0.57。[验证复核](../../../runs/20261121/EXP-DAT-059_202611212000/validation_0_570_results.json) · [测试复核](../../../runs/20261121/EXP-DAT-059_202611212000/test_0_570_results.json)

在混合集 v6 中，给验证和测试侧的 B3 / 0.46、B3 / 0.49、B7 / 0.57 各预留5个不重复结构后，目标预留均可填满；每带对仍按10个分配，只有 B1 验证侧缺2个。[频率约束示例分配](../../../runs/20261121/EXP-DAT-059_202611212000/mixed_v6_frequency_assignment.json) 这里的5个是检验覆盖与数量是否兼容的示例，不是新增的最终验收配额。
