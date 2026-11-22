---
title: EXP-DAT-131 冻结评估粗筛
summary: B1、B2、B6冻结候选完成粗筛，330个进入密集复核。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-131
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1536个冻结后代81点MPB及330个待密集复核候选
dataset_scope: B1、B2、B6验证与测试独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-131_202611220910
---

# EXP-DAT-131 冻结评估粗筛

验证和测试各768个冻结后代通过筛查并完成81点 MPB；按事先固定顺序，每组最多64个粗开隙结构，共330个已进入密集复核。[分组和选样](../../../runs/20261122/EXP-DAT-131_202611220910/refine_inputs/manifest.json) · [后代筛查](../../../runs/20261122/EXP-DAT-131_202611220910/child_near_summary.json)

| 带对及目标 | 划分 | 候选 | 粗开隙 | 全组粗覆盖目标 | 复核数 |
|---|---|---:|---:|---:|---:|
| B1 / 0.29 | 验证 | 256 | 42 | 9 | 42 |
| B1 / 0.29 | 测试 | 256 | 32 | 7 | 32 |
| B2 / 0.40 | 验证 | 256 | 251 | 96 | 64 |
| B2 / 0.40 | 测试 | 256 | 251 | 101 | 64 |
| B6 / 0.67 | 验证 | 256 | 72 | 6 | 64 |
| B6 / 0.67 | 测试 | 256 | 65 | 7 | 64 |

544个后代在既定阈值内与自身母体相近，按预定规则保留；其他需要隔离的匹配为零。粗覆盖针对整组统计，密集复核按粗开隙而非目标覆盖优先，因此不能把全组粗覆盖当作选中结构的最终命中数。测试母体及后代保持冻结，不参与训练或调参。[实验方案](../../../experiments/research/EXP-DAT-131-B1B2B6冻结评估补样.md)
