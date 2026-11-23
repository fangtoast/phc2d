---
title: EXP-DAT-113 B3 冻结目标粗筛
summary: 新冻结 B3 验证和测试母体的目标频率粗筛。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-113
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1536个固定引导候选81点 MPB及200个目标粗覆盖候选密集复核
dataset_scope: 验证和测试各768个冻结母体及其后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-113_202611220540
---

# EXP-DAT-113 B3 冻结目标粗筛

各组384个固定引导候选均完成81点 MPB；每组按预先固定顺序各选50个粗覆盖候选，经密集复核共195个稳定开隙。验证侧0.46、0.49分别可靠覆盖30、37个；测试侧分别可靠覆盖32、35个。195个结构及归一化母系均不与当时开发集、旧评估集或彼此完全重叠。[密集复核与划分检查](../../../runs/20261122/EXP-DAT-113_202611220540/evaluation_split_validation.json) · [固定分组与选样](../../../runs/20261122/EXP-DAT-113_202611220540/refine_inputs/manifest.json)

| 划分 | 目标频率 | 粗覆盖 | 密集复核候选 | 稳定开隙 | 可靠覆盖目标 |
|---|---:|---:|---:|---:|---:|
| 验证 | 0.46 | 82 / 384 | 50 | 49 | 30 |
| 验证 | 0.49 | 75 / 384 | 50 | 49 | 37 |
| 测试 | 0.46 | 94 / 384 | 50 | 50 | 32 |
| 测试 | 0.49 | 79 / 384 | 50 | 47 | 35 |

母体和后代的既定近重复检查均未隔离样本；一个后代与自身母体较近，按方案保留。PWE 参数、划分与选样规则在本批 MPB 标签前固定；此结果用于建设独立评估数据，不是生成器筛选前命中率。[母体筛查](../../../runs/20261122/EXP-DAT-113_202611220540/parent_near_summary.json) · [后代筛查](../../../runs/20261122/EXP-DAT-113_202611220540/child_near_summary.json) · [实验方案](../../../experiments/research/EXP-DAT-113-B3冻结目标评估续建.md)
