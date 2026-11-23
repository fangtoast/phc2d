---
title: EXP-DAT-153 B1B5B6冻结评估粗筛
summary: 192个冻结评估粗开隙候选经密集复核，111个保持带隙。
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
evidence_scope: 1024个冻结评估候选81点粗筛及192个粗开隙候选密集复核
dataset_scope: B1、B5、B6多频冻结评估母体及引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-153_202611221250
---

# EXP-DAT-153 B1B5B6冻结评估粗筛

验证和测试侧各512个冻结母体的引导后代均通过近重复筛查并完成81点 MPB；192个粗开隙候选经密集复核后，111个保持稳定带隙。新结构及记录母系与核验时的开发、评估库无精确重叠。[逐候选粗算](../../../runs/20261122/EXP-DAT-153_202611221250/results.json) · [密集及划分核验](../../../runs/20261122/EXP-DAT-153_202611221250/evaluation_split_validation.json)

| 划分 | 带对 | 引导频率 | 粗算候选 | 粗开隙 | 稳定开隙 | 可靠覆盖目标 |
|---|---|---:|---:|---:|---:|---:|
| 验证 | B1–B2 | 0.29 | 128 | 18 | 8 | 4 |
| 验证 | B1–B2 | 0.31 | 128 | 13 | 7 | 3 |
| 验证 | B5–B6 | 0.64 | 128 | 25 | 19 | 4 |
| 验证 | B6–B7 | 0.67 | 128 | 28 | 18 | 1 |
| 测试 | B1–B2 | 0.29 | 128 | 23 | 6 | 2 |
| 测试 | B1–B2 | 0.31 | 128 | 20 | 8 | 1 |
| 测试 | B5–B6 | 0.64 | 128 | 34 | 22 | 1 |
| 测试 | B6–B7 | 0.67 | 128 | 31 | 23 | 1 |

结构经过固定物理引导和粗开隙预选，比例不代表生成器筛选前命中率；合并新开发候选时须再次核验划分隔离。[母体筛查](../../../runs/20261122/EXP-DAT-153_202611221250/parent_near_summary.json) · [后代筛查](../../../runs/20261122/EXP-DAT-153_202611221250/child_near_summary.json) · [实验方案](../../../experiments/research/EXP-DAT-153-B1B5B6冻结评估补样.md)
