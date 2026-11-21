---
title: EXP-DAT-112 冻结评估粗筛
summary: 新冻结验证与测试母体的九带对粗开隙分配。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-112
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 2048个预冻结独立周期场的81点 MPB及固定规则候选分配
dataset_scope: 验证和测试各1024个独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-112_202611220530
---

# EXP-DAT-112 冻结评估粗筛

2,048个预冻结候选通过既定近重复检查并完成81点粗算。按每结构至多分配一个带对、每带对每划分最多50个的固定规则，共分配776个候选，密集复核进行中；这些数字还不是经过密集认证的开隙数。[划分与粗算](../../../runs/20261122/EXP-DAT-112_202611220530/refine_inputs/manifest.json) · [筛重](../../../runs/20261122/EXP-DAT-112_202611220530/near_summary.json)

| 划分 | B1 | B2 | B3 | B4 | B5 | B6 | B7 | B8 | B9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 验证 | 50 | 30 | 4 | 50 | 50 | 50 | 50 | 50 | 50 |
| 测试 | 50 | 37 | 5 | 50 | 50 | 50 | 50 | 50 | 50 |

这里的 Bn 表示 Bn–B(n+1)。分配受独立周期场生成分布和粗网格选择影响，不代表任意晶胞或生成器的命中率；B3 候选尤其稀少。测试结构只用于冻结的评估流程，不参与训练或模型选参。[实验方案](../../../experiments/research/EXP-DAT-112-冻结周期场评估续建.md)

B3 验证侧4个粗开隙候选经密集复核后1个稳定开隙，测试侧5个中1个稳定开隙，两侧均没有可靠覆盖参考频率0.46；测试侧 B7 的50个候选中24个稳定开隙、没有可靠覆盖0.57。其他组仍在计算。[验证 B3](../../../runs/20261122/EXP-DAT-112_202611220530/validation_b03_refinement_results.json) · [测试 B3](../../../runs/20261122/EXP-DAT-112_202611220530/test_b03_refinement_results.json) · [测试 B7](../../../runs/20261122/EXP-DAT-112_202611220530/test_b07_refinement_results.json)
