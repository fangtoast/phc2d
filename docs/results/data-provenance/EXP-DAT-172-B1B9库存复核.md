---
title: EXP-DAT-172 B1B9库存复核
summary: 113个历史粗开隙候选密集复核后，B1保留2个、B9保留39个稳定开隙。
page_type: evidence
status: draft
audience: 数据与物理计算研究者
owner: fangxiao
last_reviewed: 2026-11-23
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-172
evidence_level: solver_replay
evidence_date: 2026-11-23
evidence_scope: 113个历史开发粗开隙候选的密集波矢与空间分辨率复核
dataset_scope: B1与B9历史开发候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261123/EXP-DAT-172_202611230500
---

# EXP-DAT-172 B1B9库存复核

历史粗频谱中为 B1、B9 各选64个候选，近重复检查隔离15个；其余113个经 M9 密集波矢和分辨率复核，41个保持稳定开隙，已纳入[混合集 v42](../../../runs/20261122/EXP-DAT-162_202611221420/remote_v42/audit_v42.json)。[来源核验](../../../runs/20261123/EXP-DAT-172_202611230500/source_evidence.json) · [近重复检查](../../../runs/20261123/EXP-DAT-172_202611230500/near_summary.json) · [密集复核](../../../runs/20261123/EXP-DAT-172_202611230500/dense_comparison.json)

| 带对 | 筛重后候选 | 稳定开隙 | 可靠覆盖各自粗带隙中心 |
|---|---:|---:|---:|
| B1–B2 | 57 | 2 | 0 |
| B9–B10 | 56 | 39 | 23 |

B1 的57个候选均通过数值门，密集复核后只有3个仍为原始正带隙，其中2个在扣除不确定度后保持开隙；与粗频谱相比，上、下带边的平均变化分别约为−0.00784、+0.00540。采样密度与空间分辨率同时变化，不能将差异归因于其中一项；本批来自历史粗标签预选，不代表所有结构或频率的可行性。[带边诊断](../../../runs/20261123/EXP-DAT-172_202611230500/b1_edge_diagnostic.json) · [实验方案](../../../experiments/research/EXP-DAT-172-B1B9库存补缺.md)
