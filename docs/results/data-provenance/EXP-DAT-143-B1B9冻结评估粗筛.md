---
title: EXP-DAT-143 B1B9冻结评估粗筛
summary: B1、B9冻结候选完成粗筛，200个进入密集复核。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-143
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1024个冻结后代81点MPB及200个待密集复核候选
dataset_scope: B1、B9验证与测试独立母体
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-143_202611221110
---

# EXP-DAT-143 B1B9冻结评估粗筛

验证和测试各512个冻结后代完成81点 MPB；按事先固定顺序，每组最多64个粗开隙结构，共200个进入密集复核。[分组和选样](../../../runs/20261122/EXP-DAT-143_202611221110/refine_inputs/manifest.json) · [后代筛查](../../../runs/20261122/EXP-DAT-143_202611221110/child_near_summary.json)

| 带对及目标 | 划分 | 候选 | 粗开隙 | 全组粗覆盖目标 | 复核数 |
|---|---|---:|---:|---:|---:|
| B1 / 0.29 | 验证 | 256 | 32 | 4 | 32 |
| B1 / 0.29 | 测试 | 256 | 41 | 2 | 41 |
| B9 / 0.94 | 验证 | 256 | 70 | 1 | 64 |
| B9 / 0.94 | 测试 | 256 | 63 | 1 | 63 |

849个后代在阈值内与自身母体相近并按预定规则保留；其他需要隔离的匹配为零。粗覆盖针对整组统计，复核按粗开隙而非目标覆盖优先；不能把粗覆盖当作最终命中。测试母体和后代保持冻结。[实验方案](../../../experiments/research/EXP-DAT-143-B1B9冻结评估补样.md)
