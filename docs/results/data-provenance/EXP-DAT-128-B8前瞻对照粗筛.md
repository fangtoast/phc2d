---
title: EXP-DAT-128 B8前瞻对照粗筛
summary: 新候选前瞻对照的两个条件组各确认一个目标频率命中，随机组均为零。
page_type: evidence
status: draft
audience: 数据与主动学习研究者
owner: fangxiao
last_reviewed: 2026-11-22
reading_time: 3 minutes
primary_layer: L3
experiment_id: EXP-DAT-128
evidence_level: solver_replay
evidence_date: 2026-11-22
evidence_scope: 两个条件组及共享随机组各64次81点MPB查询和7个粗覆盖候选密集复核
dataset_scope: 新生成的512个B8物理引导候选
validation_backend: mixed
evidence_status: pilot
source_artifacts:
  - runs/20261122/EXP-DAT-128_202611220840
---

# EXP-DAT-128 B8前瞻对照粗筛

在新生成的512个候选中，固定模型在实际 MPB 查询之前分别为 0.80 和 0.84 选样。各条件组查询64个，密集复核后各确认1个对应频率命中；共用随机组64次查询在两个频率均确认0个。三组去重后共查询151个结构，其中任一目标粗覆盖的7个结构经密集复核，3个保持开隙。[冻结选样](../../../runs/20261122/EXP-DAT-128_202611220840/selection/selection.json) · [密集复核](../../../runs/20261122/EXP-DAT-128_202611220840/dense_comparison.json)

| 组别 | 查询数 | B8–B9 粗开隙 | 粗覆盖 0.80 | 粗覆盖 0.84 |
|---|---:|---:|---:|---:|
| 0.80 条件 | 64 | 27 | 4 | 1 |
| 0.84 条件 | 64 | 23 | 1 | 2 |
| 共用随机 | 64 | 23 | 1 | 1 |

| 目标频率 | 条件组查询 | 可靠目标命中 | 随机组查询 | 可靠目标命中 |
|---|---:|---:|---:|---:|
| 0.80 | 64 | 1 | 64 | 0 |
| 0.84 | 64 | 1 | 64 | 0 |

本次母体及后代均通过既定近重复筛查，105个后代与自身母体相近并按事先规则保留；筛查范围包含历史数据、并行批次和冻结评估结构。[母体筛查](../../../runs/20261122/EXP-DAT-128_202611220840/parent_near_summary.json) · [后代筛查](../../../runs/20261122/EXP-DAT-128_202611220840/child_near_summary.json)

命中数很少，未粗覆盖的结构没有逐一密集复核，因此差异仅是本池初步信号。单一新候选池不能证明九带对和所有频率均有效；该选样对照也不是生成器筛选前命中率。[逐候选粗算](../../../runs/20261122/EXP-DAT-128_202611220840/coarse_summary.json) · [实验方案](../../../experiments/research/EXP-DAT-128-B8独立候选主动选样前瞻对照.md)
