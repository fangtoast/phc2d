---
title: EXP-DAT-153 B1B5B6冻结评估粗筛
summary: 冻结评估候选中192个粗开隙晶胞进入密集复核。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-153
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1024个预冻结验证与测试候选的81点MPB粗筛
dataset_scope: B1、B5、B6多频冻结评估母体及引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-153_202611221250
---

# EXP-DAT-153 B1B5B6冻结评估粗筛

验证和测试侧各512个冻结母体的引导后代均通过近重复筛查并完成81点 MPB；按预先固定顺序将192个粗开隙候选送入密集复核。[逐候选粗算](../../../runs/20261122/EXP-DAT-153_202611221250/results.json) · [复核清单](../../../runs/20261122/EXP-DAT-153_202611221250/refine_inputs/manifest.json)

| 划分 | 带对 | 引导频率 | 粗算候选 | 粗开隙 | 粗覆盖目标 |
|---|---|---:|---:|---:|---:|
| 验证 | B1–B2 | 0.29 | 128 | 18 | 5 |
| 验证 | B1–B2 | 0.31 | 128 | 13 | 3 |
| 验证 | B5–B6 | 0.64 | 128 | 25 | 6 |
| 验证 | B6–B7 | 0.67 | 128 | 28 | 2 |
| 测试 | B1–B2 | 0.29 | 128 | 23 | 2 |
| 测试 | B1–B2 | 0.31 | 128 | 20 | 1 |
| 测试 | B5–B6 | 0.64 | 128 | 34 | 2 |
| 测试 | B6–B7 | 0.67 | 128 | 31 | 1 |

密集复核及与最新开发集的划分隔离审计正在进行；粗开隙不是最终可靠正带隙，也不代表生成器筛选前命中率。[母体筛查](../../../runs/20261122/EXP-DAT-153_202611221250/parent_near_summary.json) · [后代筛查](../../../runs/20261122/EXP-DAT-153_202611221250/child_near_summary.json) · [实验方案](../../../experiments/research/EXP-DAT-153-B1B5B6冻结评估补样.md)
