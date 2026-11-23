---
title: EXP-DAT-156 B1B8冻结评估粗筛
summary: 188个冻结评估候选密集复核后，89个保留开隙。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-156
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 1024个预冻结候选81点粗筛及188个粗开隙候选密集复核
dataset_scope: B1与B8冻结评估母体及引导后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-156_202611221320
---

# EXP-DAT-156 B1B8冻结评估粗筛

验证和测试侧各512个冻结母体的引导后代均通过近重复筛查并完成81点 MPB；按预先固定顺序各组选最多64个粗开隙候选，共188个进入密集复核。[逐候选粗算](../../../runs/20261122/EXP-DAT-156_202611221320/results.json) · [复核清单](../../../runs/20261122/EXP-DAT-156_202611221320/refine_inputs/manifest.json)

| 划分 | 带对 | 引导频率 | 粗算候选 | 粗开隙 | 全组粗覆盖目标 | 进入密集复核 |
|---|---|---:|---:|---:|---:|---:|
| 验证 | B1–B2 | 0.29 | 256 | 30 | 6 | 30 |
| 验证 | B8–B9 | 0.80 | 256 | 77 | 2 | 64 |
| 测试 | B1–B2 | 0.29 | 256 | 30 | 3 | 30 |
| 测试 | B8–B9 | 0.80 | 256 | 73 | 3 | 64 |

188个候选密集复核后有89个保留稳定开隙。B1 验证与测试分别为15/30、7/30个稳定开隙，可靠覆盖0.29分别为3个、2个；B8 验证与测试分别为28/64、39/64个稳定开隙，但可靠覆盖0.80均为0。B8 两组分别有1个、2个粗覆盖目标进入本批，但均未通过可靠覆盖判定。[密集复核与隔离检查](../../../runs/20261122/EXP-DAT-156_202611221320/evaluation_split_validation.json)

B8 其余粗开隙候选在另一个事后库存补样中复核，结果须分开解释。粗算比例与预选后复核比例均不代表生成器筛选前命中率。[母体筛查](../../../runs/20261122/EXP-DAT-156_202611221320/parent_near_summary.json) · [后代筛查](../../../runs/20261122/EXP-DAT-156_202611221320/child_near_summary.json) · [实验方案](../../../experiments/research/EXP-DAT-156-B1B8冻结评估补样.md)
