---
title: EXP-DAT-052 冻结B3目标候选粗筛
summary: 锁定母系与频率后，四组各选12个粗覆盖候选进行密集复核。
page_type: evidence
status: draft
audience: 数据与泛化评估研究者
owner: fangxiao
last_reviewed: 2026-11-21
reading_time: 2 minutes
primary_layer: L3
experiment_id: EXP-DAT-052
evidence_level: solver_replay
evidence_date: 2026-11-21
evidence_scope: 锁定谱系和引导规则后的512个二值晶胞81点MPB
dataset_scope: 验证与测试各256个新独立场后代
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261121/EXP-DAT-052_202611211830
---

# EXP-DAT-052 冻结B3目标候选粗筛

四组密集复核均已完成，每组各自预先选出12个不同母体候选。表中可靠覆盖按带边数值不确定度收紧后判断；这些是评估数据构建结果，不是生成器命中率。

| 划分 | 指定频率 | 稳定正带隙 | 可靠覆盖指定频率 |
|---|---:|---:|---:|
| 验证 | 0.46 | 12 | 11 |
| 验证 | 0.49 | 9 | 8 |
| 测试 | 0.46 | 11 | 5 |
| 测试 | 0.49 | 11 | 8 |

[验证0.46](../../../runs/20261121/EXP-DAT-052_202611211830/validation_0_460_results.json) · [验证0.49](../../../runs/20261121/EXP-DAT-052_202611211830/validation_0_490_results.json) · [测试0.46](../../../runs/20261121/EXP-DAT-052_202611211830/test_0_460_results.json) · [测试0.49](../../../runs/20261121/EXP-DAT-052_202611211830/test_0_490_results.json)

在母系、验证和测试划分、各自目标频率与引导参数冻结后，512个新二值晶胞完成81点 MPB 粗算。四组分别由128个不同母体产生；按事先登记的顺序每组最多选12个粗覆盖结构做密集复核。[冻结分组和选样](../../../runs/20261121/EXP-DAT-052_202611211830/refine_inputs/manifest.json)

| 划分 | 指定频率 | 粗覆盖 | 已选密集复核 |
|---|---:|---:|---:|
| 验证 | 0.46 | 32 / 128 | 12 |
| 验证 | 0.49 | 35 / 128 | 12 |
| 测试 | 0.46 | 32 / 128 | 12 |
| 测试 | 0.49 | 31 / 128 | 12 |

母体及其后代均按40像素周期对齐阈值与已知几何和彼此筛查，未发现需隔离的近匹配；阈值之外的相似性仍需审计。[母体筛查](../../../runs/20261121/EXP-DAT-052_202611211830/parent_near_summary.json) · [后代筛查](../../../runs/20261121/EXP-DAT-052_202611211830/child_near_summary.json) 目前仅是评估数据建设的粗筛结果，48个候选的稳定带隙和可靠频率覆盖仍需密集复核；模型没有在此测试组上评估或调参。
